# Release checklist

- [x] Record source revisions, toolchain assumptions and third-party notices.
- [x] Check the source ZIP rebuild and the development executable against trusted fixtures.
- [x] Check AnTT model, project libraries, negative control, documentation and timing samples.
- [x] Enable GitHub private vulnerability reporting.
- [x] Review the hosted Linux experiment, public gallery and source preview notes.

## Additional requirements before distributing executables
- [ ] Rebuild on native x86-64-v3 Linux. Provision an isolated, trusted, disposable runner labelled rattle with Bazelisk, GCC, Rustup, Python 3.12 and Pillow 12.2.0. Allow 32 GiB or more and ample disk. Restrict its runner group to the reviewed workflow.
- [ ] Run the source-based workflow manually on reviewed main. Require the tests, negative proof control and clean Bazel gate. Review any open goals or omissions.
- [ ] Review executable hashes and bundled licenses before distributing binaries.
