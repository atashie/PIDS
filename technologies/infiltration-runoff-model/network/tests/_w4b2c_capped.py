"""W4b-2c U11 (prereg §3.1, §7 deviation 1 (b)): a pytest plugin that switches Coupler's correction_wall default to "capped" for
a run of test_w4b2w.py. Loaded with `-p _w4b2c_capped`; nothing else imports it."""


def pytest_configure(config):
    from pids_network.sidecar import coupler as cm
    orig = cm.Coupler.__init__

    def init(self, *a, **kw):
        if kw.get("exchange_correction") and kw.get("contact", "lumped") == "lumped":   # §7 deviation 1 (e): a coupler without the
            kw.setdefault("correction_wall", "capped")                                    # correction has no correction wall
        orig(self, *a, **kw)
    cm.Coupler.__init__ = init
    print("W4b-2c plugin: correction_wall=capped")
