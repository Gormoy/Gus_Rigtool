# 5.8.0.1: Make controls stopped in the new window (Gus: "I'm having this problem to create shapes" -
# 'float' object has no attribute 'split'). Make controls read each field by asking "check box? number field? text
# field?" in turn; the new window said yes to the first for every field, so Stack '_offset' was read as 0.0 and
# saved. Now a field asked as another kind says no (as Maya does), every setting keeps the kind of its default, and
# a bad saved value is put back.
exec(open("test_570.py").read().split("# --- 1.")[0])
from unittest import mock
from gus_rigtool.newui import window, proxy, render
from gus_rigtool.tools import controls_tab as CT
from gus_rigtool.core import utils, make_controls as MC

utils.save_setting(CT.SETTINGS_KEY, {"stack": "_offset", "name": "", "centre_prefix": ""})
f = window.Frame()
f.go(("controls_tab", 1)); app.processEvents()
stack = CT.N("Stack")
check("the Stack field is in the new window", proxy.REGISTRY.get(stack) is not None and
      proxy.REGISTRY[stack].kind == "textField")
check("asked 'is it a check box?' / 'a number field?': no (5.8.0 said yes to both)",
      proxy.cmds.checkBox(stack, exists=True) is False and proxy.cmds.floatField(stack, exists=True) is False)
try:
    proxy.cmds.floatField(stack, query=True, value=True); err = ""
except RuntimeError as e:
    err = str(e)
check("...read as a number field: refused, as Maya does (5.8.0 gave 0.0)", "is a textField, not a floatField" in err)
check("...read as what it is: its text", proxy.cmds.textField(stack, query=True, text=True) == "_offset")
s = CT.settings()
check("Make controls' settings in the new window: Stack, Name, Centre prefix are text",
      s["stack"] == "_offset" and s["name"] == "" and s["centre_prefix"] == "")
check("...the check boxes and numbers still read right", isinstance(s["auto_size"], bool) and
      isinstance(s["size"], float) and isinstance(s["face"], int))
got = {}
with mock.patch.object(CT, "make_targets", lambda *a: (["|Check_jnt"], [])), \
        mock.patch.object(MC, "make", lambda targets, **k: got.update(k) or [("Check_jnt", "|Check_ctrl")]), \
        mock.patch.object(CT, "on_controls", lambda *a: []), mock.patch.object(CT, "refresh", lambda *a: None):
    CT.make()
check("Make: the control gets its '_offset' group (5.8.0: 'float' object has no attribute 'split')",
      got.get("stack") == ["_offset"])
utils.save_setting(CT.SETTINGS_KEY, {"stack": 0.0, "name": 0.0, "centre_prefix": 0.0, "size": "big", "lock": 0.5})
s = CT._typed(utils.tool_settings(CT.SETTINGS_KEY, CT.DEFAULTS))
check("a bad value 5.8.0 saved is put back: Stack '_offset', Name and Centre prefix empty",
      s["stack"] == "_offset" and s["name"] == "" and s["centre_prefix"] == "")
check("...any setting of the wrong kind gets its default (a size that isn't a number, a tick that isn't a tick)",
      s["size"] == CT.DEFAULTS["size"] and s["lock"] == CT.DEFAULTS["lock"])
check("...the page is drawn from the repaired values", "_typed(utils.tool_settings(SETTINGS_KEY, DEFAULTS))" in
      open(CT.__file__).read())
check("Stack with two groups: both, in order", CT.parse_stack("_offset, sdk") == ["_offset", "_sdk"] and
      CT.parse_stack("") == ["_offset"] and CT.parse_stack(0.0) == ["_offset"])
check("only the value fields refuse another kind (a button, a layout: as before)",
      render.VALUE_KINDS == frozenset(("checkBox", "floatField", "intField", "textField", "optionMenu",
                                       "radioButtonGrp")))
wc = open(os.path.join(ROOT, "realmaya", "window_checks.py")).read()
check("Test this release: Make controls in the new window - text read as text, a control and its group made",
      "Stack, Name and Centre prefix read as text in the new window" in wc and "CT.make()" in wc)
print("%d/%d passed" % (sum(ok), len(ok)))
