"""Transport and persistent spending reservations for optional FLUX outpainting.

No pixel operations. Every amount is an integer upper bound in US cents.
An uncertain request keeps its reservation, including after process death.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import time
from urllib.parse import urlparse, quote
from urllib.request import build_opener, HTTPRedirectHandler, Request

API = "https://api.bfl.ai/v1/"
ENDPOINT = "flux-tools/outpainting-v1"


class Deferred(Exception):
    """Continue other tasks, retaining this item for review."""


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(url, token=None, body=None):
    target = urlparse(url)
    domain = target.hostname or ""
    if target.scheme != "https" or target.port not in (443, None) or target.username:
        raise Deferred("Unexpected provider URL")
    if token:
        if domain != "api.bfl.ai" and not domain.endswith(".bfl.ai"):
            raise Deferred("Unexpected polling host")
    elif not domain.endswith((".bfl.ai", ".bfl.delivery", ".blob.core.windows.net",
                              ".amazonaws.com", ".bfl.ml", ".bfl.delivery.net")):
        raise Deferred("Check the signed result host before downloading")
    headers = {"Accept":"application/json", "x-key":token} if token else {}
    if body is not None:
        headers["Content-Type"]="application/json"
    req = Request(url, data=json.dumps(body).encode() if body is not None else None, headers=headers)
    try:
        with build_opener(DirectOnly()).open(req, timeout=60) as response:
            limit = (1 if token else 80)*1024*1024
            data=response.read(limit+1)
            if len(data)>limit:
                raise Deferred("Response too large")
            return json.loads(data) if token else data
    except (OSError,ValueError) as exc:
        # Never print tokens or signed URLs.
        raise Deferred(f"Provider response unavailable ({type(exc).__name__})") from None


class Ledger:
    def __init__(self, project, project_cents, run_cents, rate):
        self.root=Path(project).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.project_cents,self.run_cents,self.rate=project_cents,run_cents,rate
        if not all(type(v) is int and 0<v<=100_000_000 for v in (project_cents, run_cents, rate)):
            raise ValueError("Set positive project, run and rate limits in US cents")
        self.run_id=os.urandom(16).hex()
        self.db=sqlite3.connect(self.root/"reservations.sqlite",timeout=30)
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                task TEXT PRIMARY KEY, run TEXT NOT NULL, bound INTEGER NOT NULL,
                status TEXT NOT NULL, remote_id TEXT, poll TEXT, digest TEXT)""")
            self.db.execute("CREATE TABLE IF NOT EXISTS limits (id INTEGER PRIMARY KEY, cap INTEGER)")
            self.db.execute("INSERT OR IGNORE INTO limits VALUES(1,?)",(project_cents,))
            if self.db.execute("SELECT cap FROM limits WHERE id=1").fetchone()[0]!=project_cents:
                raise ValueError("Use the existing project cap for this ledger")

    def reserve(self, task, bound):
        if not 0<bound<=100_000_000:
            raise Deferred("Missing cost bound")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT status,remote_id,poll,digest FROM jobs WHERE task=?",(task,)).fetchone()
            if row:
                if row[0]=="reserved":
                    raise Deferred("Prior submission unresolved, reservation retained")
                return row
            total,local=self.db.execute("""SELECT COALESCE(SUM(bound),0),
                COALESCE(SUM(CASE WHEN run=? THEN bound ELSE 0 END),0) FROM jobs""",(self.run_id,)).fetchone()
            if total+bound>self.project_cents or local+bound>self.run_cents:
                raise Deferred("Budget exhausted")
            self.db.execute("INSERT INTO jobs(task,run,bound,status) VALUES(?,?,?,'reserved')",
                            (task,self.run_id,bound))
        return None

    def summary(self):
        amount,pending=self.db.execute("""SELECT COALESCE(SUM(bound),0),
            COUNT(CASE WHEN status!='ready' THEN 1 END) FROM jobs""").fetchone()
        return dict(project_bound_cents=amount, unresolved=pending, cap_cents=self.project_cents)

    def expand(self, ref, width, height, x, y, transport=request):
        if min(width,height)<64 or width*height>4194304:
            raise Deferred("Canvas outside FLUX Outpainting limits")
        params=dict(width=width,height=height,reference_offset_x=x,reference_offset_y=y,
                    auto_crop=False,mode="high",output_format="png")
        task=hashlib.sha256(json.dumps(params,sort_keys=True).encode()+b"\0"+ref).hexdigest()
        target=self.root/(task+".png")
        token=os.environ.get("BFL_API_KEY")
        if not token:
            raise Deferred("No BFL_API_KEY")
        # Round up conservatively by decimal megapixels. The supplied tariff
        # must include any provider fees. Never release a bound on timeout.
        bound=((width*height+999999)//1000000)*self.rate
        row=self.reserve(task,bound)
        if row and row[0]=="ready":
            if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest()!=row[3]:
                raise Deferred("Missing or changed cached result")
            return target
        if not row:
            response=transport(API+ENDPOINT,token,dict(params,input_image=base64.b64encode(ref).decode()))
            if not isinstance(response,dict) or not response.get("id"):
                raise Deferred("Unconfirmed submission")
            job=str(response["id"])
            poll=response.get("polling_url") or API+"get_result?id="+quote(job,safe="")
            if not isinstance(poll,str):
                raise Deferred("Invalid polling address, reservation retained")
            with self.db:
                self.db.execute("UPDATE jobs SET status='poll', remote_id=?,poll=? WHERE task=?",
                                (job,poll,task))
        else:
            poll=row[2]
        for _ in range(60):
            result=transport(poll,token)
            if not isinstance(result,dict):
                raise Deferred("Invalid status response, reservation retained")
            if result.get("status")=="Ready":
                details=result.get("result")
                if not isinstance(details,dict) or not isinstance(details.get("sample"),str):
                    raise Deferred("Missing result address, retry polling")
                data=transport(details["sample"])
                if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data)<24 or (
                    int.from_bytes(data[16:20],"big"),int.from_bytes(data[20:24],"big"))!=(width,height):
                    raise Deferred("Expected full-size PNG from provider")
                tmp=target.with_suffix("."+self.run_id+".tmp")
                tmp.write_bytes(data)
                with self.db:
                    tmp.replace(target)
                    self.db.execute("UPDATE jobs SET status='ready',digest=? WHERE task=?",
                                    (hashlib.sha256(data).hexdigest(),task))
                return target
            if result.get("status") not in ("Pending","Processing","Queued"):
                raise Deferred("Remote job not ready, reconcile before retry")
            time.sleep(2)
        raise Deferred("Polling timed out, next run can resume by job ID")
