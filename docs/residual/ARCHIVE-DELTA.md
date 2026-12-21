# Dense checkpoint archive rehearsal

A full round 1920 archive for seed 4201 took 738 MiB on monitor-middle. Keeping the verified round 1856 parent and storing only the new checkpoint, metadata, manifest and 64 new pairs of measurements required another 363 MiB. Rebuilding into an empty directory produced 738 MiB and verified every file against the original round 1920 manifest and checkpoint sidecar. Sizes are rounded disk usage. Existing archives remain in place.

Use independent read-only inputs with no hard links. The parent must be a full archive from the preceding 64-round boundary. Keep that parent available until all dependent archives are retired. Reserve space for full reconstruction. This operation copies files and never removes its inputs. Training and promotion rules are unchanged.

```sh
old=0c5833a124142f466fa62b523da4aa684cb8b23ee728d340b15aa2567c0ef579
new=44c7abe9ded89472222ce3755873398471afec8e23b77dcc14f130ff3a398398
python -BS -m tools.residual.archive_delta "$PARENT" "$FULL" "$PART" "$old" "$new" 1920
python -BS -m tools.residual.archive_delta "$PARENT" "$PART" "$RESTORED" "$old" "$new" 1920 --restore
(cd "$RESTORED" && sha256sum --quiet -c source.sha256 && sha256sum -c slot0.sha256)
python -BS -m unittest sss_tests.test_archive_delta sss_tests.test_ascii_history_integrity
```

The pins above apply only to this seed and these archives. This validates file reconstruction. Training restart from the reconstructed checkpoint has yet to be tested.
