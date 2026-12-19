"""Expose each library's own upstream Rattle check, conditional on its dependencies."""

load("@rattle//bazel:proofs.bzl", "ProofInfo")

def _local_theorems(ctx):
    # A library's own theorem includes its MIR type check. The upstream rule
    # supplies the complete dependency contract and layout inputs. The full
    # build additionally needs every dependency theorem and the link verdict.
    return [DefaultInfo(files = depset([dep[ProofInfo].theorem for dep in ctx.attr.libraries]))]

library_theorems = rule(
    implementation = _local_theorems,
    attrs = {"libraries": attr.label_list(providers = [ProofInfo], mandatory = True)},
)
