// Runs a program on a separate, never-shown Windows desktop ("CreationTests") so its windows can
// neither take focus nor appear over the user's windows, then returns its exit code. The program
// still renders on the GPU and writes to this process's stdout and stderr. If this process is
// ended (a timeout, a script's cleanup), the program ends with it (job object).
//   HiddenDesktop.exe <program> [args...]
// Built on first use by tools/run_background.sh (Windows PowerShell's Add-Type, C# 5).
using System;
using System.Runtime.InteropServices;
using System.Text;

public static class HiddenDesktop {
	const string DESKTOP = "CreationTests";
	const uint GENERIC_ALL = 0x10000000;
	const int STARTF_USESTDHANDLES = 0x100;
	const uint HANDLE_FLAG_INHERIT = 1;
	const uint INFINITE = 0xFFFFFFFF;
	const int JobObjectExtendedLimitInformation = 9;
	const uint JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000;

	[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
	struct STARTUPINFO {
		public int cb; public string lpReserved; public string lpDesktop; public string lpTitle;
		public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags;
		public short wShowWindow, cbReserved2; public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError;
	}
	[StructLayout(LayoutKind.Sequential)]
	struct PROCESS_INFORMATION { public IntPtr hProcess, hThread; public int dwProcessId, dwThreadId; }
	[StructLayout(LayoutKind.Sequential)]
	struct BASIC_LIMIT {
		public long PerProcessUserTimeLimit, PerJobUserTimeLimit; public uint LimitFlags;
		public UIntPtr MinimumWorkingSetSize, MaximumWorkingSetSize; public uint ActiveProcessLimit;
		public UIntPtr Affinity; public uint PriorityClass, SchedulingClass;
	}
	[StructLayout(LayoutKind.Sequential)]
	struct IO_COUNTERS { public ulong a, b, c, d, e, f; }
	[StructLayout(LayoutKind.Sequential)]
	struct EXTENDED_LIMIT {
		public BASIC_LIMIT Basic; public IO_COUNTERS Io; public UIntPtr ProcessMemoryLimit, JobMemoryLimit,
		PeakProcessMemoryUsed, PeakJobMemoryUsed;
	}

	[DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
	static extern IntPtr CreateDesktopW(string name, IntPtr device, IntPtr devmode, uint flags, uint access, IntPtr sa);
	[DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
	static extern bool CreateProcessW(string app, StringBuilder cmd, IntPtr pa, IntPtr ta, bool inherit, uint flags,
		IntPtr env, string cwd, ref STARTUPINFO si, out PROCESS_INFORMATION pi);
	[DllImport("kernel32.dll")] static extern IntPtr GetStdHandle(int which);
	[DllImport("kernel32.dll")] static extern bool SetHandleInformation(IntPtr h, uint mask, uint flags);
	[DllImport("kernel32.dll")] static extern uint WaitForSingleObject(IntPtr h, uint ms);
	[DllImport("kernel32.dll")] static extern bool GetExitCodeProcess(IntPtr h, out uint code);
	[DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateJobObjectW(IntPtr sa, string name);
	[DllImport("kernel32.dll")] static extern bool SetInformationJobObject(IntPtr job, int cls, ref EXTENDED_LIMIT info, int size);
	[DllImport("kernel32.dll")] static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);

	// Windows command-line quoting (the rules CommandLineToArgvW and the C runtime read back).
	static string Quote(string a) {
		if (a.Length > 0 && a.IndexOfAny(new char[] { ' ', '\t', '"' }) < 0) return a;
		StringBuilder s = new StringBuilder("\"");
		int slashes = 0;
		foreach (char c in a) {
			if (c == '\\') { slashes++; continue; }
			if (c == '"') { s.Append('\\', slashes * 2 + 1); s.Append('"'); }
			else { s.Append('\\', slashes); s.Append(c); }
			slashes = 0;
		}
		s.Append('\\', slashes * 2);
		return s.Append('"').ToString();
	}

	public static int Main(string[] args) {
		if (args.Length < 1) { Console.Error.WriteLine("usage: HiddenDesktop.exe <program> [args...]"); return 2; }
		IntPtr desk = CreateDesktopW(DESKTOP, IntPtr.Zero, IntPtr.Zero, 0, GENERIC_ALL, IntPtr.Zero);
		if (desk == IntPtr.Zero) { Console.Error.WriteLine("HiddenDesktop: CreateDesktop failed, error " + Marshal.GetLastWin32Error()); return 3; }
		StringBuilder cmd = new StringBuilder();
		foreach (string a in args) { if (cmd.Length > 0) cmd.Append(' '); cmd.Append(Quote(a)); }
		STARTUPINFO si = new STARTUPINFO();
		si.cb = Marshal.SizeOf(typeof(STARTUPINFO));
		si.lpDesktop = "WinSta0\\" + DESKTOP;
		si.dwFlags = STARTF_USESTDHANDLES;
		si.hStdInput = GetStdHandle(-10);
		si.hStdOutput = GetStdHandle(-11);
		si.hStdError = GetStdHandle(-12);
		foreach (IntPtr h in new IntPtr[] { si.hStdInput, si.hStdOutput, si.hStdError })
			if (h != IntPtr.Zero && h != new IntPtr(-1)) SetHandleInformation(h, HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT);
		IntPtr job = CreateJobObjectW(IntPtr.Zero, null);
		EXTENDED_LIMIT limit = new EXTENDED_LIMIT();
		limit.Basic.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
		SetInformationJobObject(job, JobObjectExtendedLimitInformation, ref limit, Marshal.SizeOf(typeof(EXTENDED_LIMIT)));
		PROCESS_INFORMATION pi;
		if (!CreateProcessW(null, cmd, IntPtr.Zero, IntPtr.Zero, true, 0, IntPtr.Zero, null, ref si, out pi)) {
			Console.Error.WriteLine("HiddenDesktop: could not start " + args[0] + ", error " + Marshal.GetLastWin32Error());
			return 4;
		}
		AssignProcessToJobObject(job, pi.hProcess);
		WaitForSingleObject(pi.hProcess, INFINITE);
		uint code;
		GetExitCodeProcess(pi.hProcess, out code);
		return (int)code;
	}
}
