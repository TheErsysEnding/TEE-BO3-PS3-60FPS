// bootmode <ip> read | system : reads the start mode the console will use at its next restart; "system" sets System Software Mode (the normal XMB) with the documented soft reset.
// Adds its own target entry, touches no other entry and removes its own again.
using System; using System.Threading; using T = PS3TMAPI;
class P {
  static bool Ok(T.SNRESULT r) { return (int)r >= 0; } static void L(string f, params object[] a) { Console.WriteLine(a.Length == 0 ? f : string.Format(f, a)); }
  static void Read(int t, string w) { T.BootParameter b; T.BootParameterMask bm; T.ResetParameter r; T.ResetParameterMask rm; T.SystemParameter s; T.SystemParameterMask sm; var q = T.GetResetParameters(t, out b, out bm, out r, out rm, out s, out sm);
    L("{0}: {1} boot {2:x} ({3}) mask {4:x} reset {5:x} mask {6:x} system {7:x} mask {8:x}", w, q, (ulong)b, b, (ulong)bm, (ulong)r, (ulong)rm, (ulong)s, (ulong)sm); }
  static int Main(string[] a) {
    int t = -1; L("init {0}", T.InitTargetComms()); var c = new T.TCPIPConnectProperties(); c.IPAddress = a[0]; c.Port = 1000; var r = T.AddTarget("bo3-start", "PS3_DBG_DEX", c, out t); L("add {0} -> {1}", r, t); if (!Ok(r)) { T.CloseTargetComms(); return 3; }
    T.ConnectStatus cs; string use; L("connect {0}", T.Connect(t, null)); T.GetConnectStatus(t, out cs, out use); for (int k = 0; k < 48 && cs != T.ConnectStatus.Connected; k++) { T.Kick(); Thread.Sleep(250); T.GetConnectStatus(t, out cs, out use); }
    L("status {0} {1}", cs, use); int e = 1;
    if (cs == T.ConnectStatus.Connected) { Thread.Sleep(800); T.Kick(); Read(t, "jetzt"); e = 0;
      if (a.Length > 1 && a[1] == "system") { var q = T.ResetEx(t, (T.BootParameter)0x11, (T.BootParameterMask)0x11, (T.ResetParameter)0, (T.ResetParameterMask)1, (T.SystemParameter)0, (T.SystemParameterMask)0); L("reset {0}", q); for (int k = 0; k < 12; k++) { T.Kick(); Thread.Sleep(250); } if (!Ok(q)) e = 2; } }
    L("disconnect {0}", T.Disconnect(t)); L("remove target {0}", T.DeleteTarget(t)); T.CloseTargetComms(); return e;
  }
}
