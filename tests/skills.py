"""Exercise the installer in an isolated home, with no real user links."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="skill test ") as temp:
    folder = Path(temp)/'.agents/skills'
    links = [folder/n for n in ('rattle-upscale','rattle-art-cuts', 'rattle-media')]

    def install(*args, success=True):
        result = subprocess.run([sys.executable,root/'scripts/install-skills.py',*args],
                                env=dict(os.environ,HOME=temp),cwd=temp,capture_output=True)
        assert (result.returncode == 0) == success, result.stderr

    install()
    install()
    for link in links:
        assert link.is_symlink() and link.resolve() == root/'skills'/link.name
        assert (link/'SKILL.md').is_file()
        assert (link.resolve().parents[1]/'scripts/art.py').is_file()
    install('--remove')
    install('--remove')
    assert not any(p.is_symlink() for p in links)
    links[1].write_text('mine')
    install(success=False)
    assert not links[0].is_symlink()
    install('--remove')
    assert links[1].read_text() == 'mine'
    links[1].unlink()
    links[1].symlink_to(Path(temp)/'unrelated')
    install(success=False)
    install('--remove')
    assert links[1].is_symlink()
    install('--directory',Path(temp)/'custom')
    assert (Path(temp)/'custom/rattle-upscale').is_symlink()
print('Skill install, repeated setup, collisions and removal passed.')
