// Reads state of the running game through the Target Manager. bo3tm <ip> <mode> <outdir> [addr:len ...]
// info: processes, threads, memory (never stops the game). regs: attach, stop, registers + call chain, continue, detach.
using System; using System.Collections.Generic; using System.IO; using System.Text; using System.Threading; using T = PS3TMAPI;
class P {
  static int t = -1; static bool Ok(T.SNRESULT r) { return (int)r >= 0; } static void L(string f, params object[] a) { Console.WriteLine(a.Length == 0 ? f : string.Format(f, a)); }
  static bool Mem(uint pid, ulong a, byte[] b) { var r = T.ProcessGetMemory(t, T.UnitType.PPU, pid, 0, a, ref b); if (!Ok(r)) L("mem {0:x}: {1}", a, r); return Ok(r); }
  static ulong R8(uint pid, ulong a) { byte[] b = new byte[8]; if (!Ok(T.ProcessGetMemory(t, T.UnitType.PPU, pid, 0, a, ref b))) return 0; Array.Reverse(b); return BitConverter.ToUInt64(b, 0); }
  static int Main(string[] a) {
    string ip = a[0], mode = a[1], dir = a[2]; Directory.CreateDirectory(dir); bool added = false; L("init {0}", T.InitTargetComms());
    T.EnumerateTargets(delegate(int id) { T.TCPIPConnectProperties c; T.TargetInfo ti = new T.TargetInfo(); ti.Target = id; ti.Flags = T.TargetInfoFlag.TargetID; T.GetTargetInfo(ref ti); if (Ok(T.GetConnectionInfo(id, out c))) { L("target {0} '{1}' {2}:{3}", id, ti.Name, c.IPAddress, c.Port); if (c.IPAddress == ip) t = id; } return 0; });
    if (t < 0) { var c = new T.TCPIPConnectProperties(); c.IPAddress = ip; c.Port = 1000; var r = T.AddTarget("bo3-181", "PS3_DBG_DEX", c, out t); L("add {0} -> {1}", r, t); if (!Ok(r)) { T.CloseTargetComms(); return 3; } added = true; }
    T.ConnectStatus cs; string use; T.GetConnectStatus(t, out cs, out use); bool dialed = false;
    if (cs != T.ConnectStatus.Connected) { L("connect {0}", T.Connect(t, null)); dialed = true; for (int k = 0; k < 48 && cs != T.ConnectStatus.Connected; k++) { T.Kick(); Thread.Sleep(250); T.GetConnectStatus(t, out cs, out use); } }
    L("status {0} {1}", cs, use);
    if (cs == T.ConnectStatus.Connected) {
      uint[] ids = null; T.SNRESULT r = 0; for (int k = 0; k < 24; k++) { r = T.GetProcessList(t, out ids); if (Ok(r) && ids != null && ids.Length > 0) break; T.Kick(); Thread.Sleep(400); } L("processes {0} {1}", r, ids == null ? 0 : ids.Length); uint pid = 0;
      if (ids != null) foreach (uint id in ids) { T.ProcessInfo i; var q = T.GetProcessInfo(t, id, out i); L("  {0:x8} {1} {2} {3}", id, q, i.Hdr.Status, i.Hdr.ELFPath); if ((i.Hdr.ELFPath ?? "").Contains("BLES02166")) pid = id; }
      if (pid == 0) pid = 0x1040200;
      if (mode == "regs") { L("attach {0}", T.ProcessAttach(t, T.UnitType.PPU, pid)); Thread.Sleep(400); T.Kick(); L("stop {0}", T.ProcessStop(t, pid)); Thread.Sleep(400); T.Kick(); }
      ulong[] pp, sg; r = T.GetThreadList(t, pid, out pp, out sg); L("threads {0} ppu={1} spu={2}", r, pp == null ? 0 : pp.Length, sg == null ? 0 : sg.Length); uint[] regs = { 0x40, 0x42, 1, 3, 4, 5, 0x43, 13, 2, 0 };
      if (pp != null) foreach (ulong id in pp) { T.PPUThreadInfoEx i; T.GetPPUThreadInfoEx(t, pid, id, out i); L("  ppu {0:x} {1} prio={2} '{3}'", id, i.State, i.Priority, i.ThreadName);
        if (mode == "regs") { ulong[] v; var q = T.ThreadGetRegisters(t, T.UnitType.PPU, pid, id, regs, out v); if (!Ok(q) || v == null) { L("     regs {0}", q); continue; } var b = new StringBuilder(); ulong sp = v[2]; for (int k = 0; k < 24 && sp != 0; k++) { ulong n = R8(pid, sp); if (n <= sp || n - sp > 0x100000) break; b.Append(" " + R8(pid, n + 16).ToString("x")); sp = n; }
          L("     pc={0:x} lr={1:x} sp={2:x} r3={3:x} r4={4:x} r5={5:x} ctr={6:x} r13={7:x} | {8}", v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], b); } }
      for (int k = 3; k < a.Length; k++) { string[] s = a[k].Split(':'); if (s[0] == "wait") { Thread.Sleep(int.Parse(s[1])); continue; } byte[] b = new byte[Convert.ToInt32(s[2], 16)]; if (Mem(pid, Convert.ToUInt64(s[1], 16), b)) { File.WriteAllBytes(Path.Combine(dir, s[0] + ".bin"), b); L("mem {0} {1} bytes {2}", s[0], b.Length, BitConverter.ToString(b, 0, Math.Min(24, b.Length)).Replace("-", "")); } }
      if (mode == "regs") { L("continue {0}", T.ProcessContinue(t, pid)); T.Kick(); }
    }
    if (dialed) L("disconnect {0}", T.Disconnect(t)); if (added) L("remove target {0}", T.DeleteTarget(t)); T.CloseTargetComms(); return 0;
  }
}
