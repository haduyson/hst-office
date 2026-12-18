import gdb
gdb.execute("set pagination off")
class Fin(gdb.FinishBreakpoint):
    def __init__(self, name):
        super().__init__(gdb.newest_frame(), internal=True); self.name = name
    def stop(self):
        rax = int(gdb.parse_and_eval("$rax")) & 0xffffffff
        print("RET %s = 0x%x" % (self.name, rax)); return False
    def out_of_scope(self): pass
class B(gdb.Breakpoint):
    def __init__(self, spec, fin):
        super().__init__(spec); self.spec = spec; self.fin = fin
    def stop(self):
        print("CALL", self.spec)
        if self.fin:
            Fin(self.spec)
        return False
for s, f in [("SwEditWin::KeyInput", False), ("SwCursorShell::HasReadonlySel", True), ("SwWrtShell::GetSelectionType", True),
             ("SwCursorShell::CursorInsideInputField", True), ("SwCursorShell::CursorInsideContentControl", True),
             ("SwFEShell::GetFlyFrameFormat", True), ("SwWrtShell::UnSelectFrame", False), ("SwWrtShell::SplitNode", False)]:
    B(s, f)
gdb.execute("continue")
