// Made-up programs for "pc_check.py stand-in": python.exe with the setup, and ps2run.exe with a window, the quick menu's display settings and the lines of the
// log that the check reads. No game, no download.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

class Game : Form {
    static readonly int[][] Sizes = {new[] {320, 240}, new[] {400, 300}, new[] {480, 360}, new[] {640, 480}}  /* fits the screen of a test machine */;
    readonly string keys, limit;
    int menu = -1, row = -1;  // the line of the menu, and that of the page; -1: not there
    int seconds, scale = 1;
    readonly System.Windows.Forms.Timer clock = new System.Windows.Forms.Timer {Interval = 1000};
    bool full, vsync = true, lag, speed;
    Size size = new Size(400, 300);

    static void Say(string line) { Console.Error.WriteLine(line); Console.Error.Flush(); }

    public Game(string[] args) {
        keys = Environment.GetEnvironmentVariable("PS2_KEYS");
        limit = Environment.GetEnvironmentVariable("PS2_PRESENT_MODE");
        foreach (string line in File.Exists(keys) ? File.ReadAllLines(keys) : new string[0]) {
            if (line == "vsync = off") vsync = false;
            if (line == "less_lag = on") lag = true;
            if (line == "show_speed = on") speed = true;
            Match m = Regex.Match(line, @"^window_size = (\d+)x(\d+)$");
            if (m.Success) size = new Size(Int32.Parse(m.Groups[1].Value), Int32.Parse(m.Groups[2].Value));
        }
        Text = "Bomberman Kart (stand-in)";
        clock.Tick += (s, e) => { if (menu < 0) Text = "Bomberman Kart (stand-in) 400.0 fps, second " + ++seconds; };  // it plays faster than the real one
        clock.Start();
        if (args.Contains("60")) Say("[rate] 60 pictures a second");
        BackColor = Color.DarkSlateBlue;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = size;
        if (args.Contains("--fullscreen")) Shown += (s, e) => Full(true);
        if (limit != null) vsync = limit != "immediate";
        Say("[gpu] Stand-in (none) on " + (Environment.GetEnvironmentVariable("PS2_GPU_BACKEND") == "vulkan" ? "Vulkan" : "Direct3D 12"));
        Say("[gpu] presenting with " + (limit == "fifo" ? "Fifo" : vsync ? "Mailbox" : "Immediate") + " (the surface offers Immediate, Mailbox, Fifo), frame latency 1");
        FormClosed += (s, e) => Say("[ee] stopped: window closed");
    }

    void Full(bool on) {
        full = on;
        FormBorderStyle = on ? FormBorderStyle.None : FormBorderStyle.Sizable;
        if (on) Bounds = Screen.FromControl(this).Bounds;
        else ClientSize = size;
    }

    void Save(string name, string value) {
        var lines = (File.Exists(keys) ? File.ReadAllLines(keys) : new string[0]).Where(l => !l.StartsWith(name + " =")).Concat(new[] {name + " = " + value});
        File.WriteAllLines(keys, lines);
        Say("[menu] " + name + " = " + value);
    }

    void Side() {
        if (row == 0) Full(!full);
        if (row == 1 && !full) {
            int at = Array.FindIndex(Sizes, s => s[1] == size.Height);
            int[] next = Sizes[(at + 1) % Sizes.Length];
            ClientSize = size = new Size(next[0], next[1]);
            Save("window_size", next[0] + "x" + next[1]);
        }
        if (row == 2 && limit == null) {
            vsync = !vsync;
            Say("[gpu] presenting with " + (vsync ? "Mailbox" : "Immediate") + " from now on");
            Save("vsync", vsync ? "on" : "off");
        }
        if (row == 3) Save("less_lag", (lag = !lag) ? "on" : "off");
        if (row == 4) Save("show_speed", (speed = !speed) ? "on" : "off");
    }

    protected override void WndProc(ref Message m) {
        if (m.Msg == 0x100) {
            int key = m.WParam.ToInt32();
            if (key == 0x70) {
                menu = menu < 0 ? 0 : -1;
                row = -1;
                Say(menu < 0 ? "[menu] the quick menu closes (its key) after 1.0 s; the game goes on" : "[menu] the quick menu opens (key F1) at frame 60; the game waits");
            } else if (menu >= 0) {
                if (key == 0x28 || key == 0x26) {
                    int by = key == 0x28 ? 1 : -1;
                    if (row < 0) menu = (menu + by + 15) % 15; else row = (row + by + 6) % 6;
                }
                if (key == 0x0D && row < 0 && menu == 8) row = 0;
                if (key == 0x27 && row >= 0) Side();
                if (key == 0x27 && row < 0 && menu == 4) Say("[menu] picture format: 16:9");
                if (key == 0x27 && row < 0 && menu == 5) Say("[menu] applied final resolution " + ++scale + "x");
                if (key == 0x1B) {
                    if (row >= 0) row = -1;
                    else { menu = -1; Say("[menu] the quick menu closes (Esc) after 1.0 s; the game goes on"); }
                }
            }
            Invalidate();
        }
        base.WndProc(ref m);
    }

    protected override void OnPaint(PaintEventArgs e) {
        for (int y = 0; y < ClientSize.Height; y += 8) e.Graphics.DrawLine(Pens.Orange, 0, y, y, ClientSize.Height);
        using (var font = new Font(FontFamily.GenericMonospace, 14))
            e.Graphics.DrawString("menu " + menu + ", line " + row + "\nVSync " + vsync + ", less lag " + lag + ", speed " + speed + "\n" + ClientSize, font, Brushes.White, 20, 20);
    }
}

class StandIn {
    [STAThread]
    static int Main(string[] args) {
        string me = System.Reflection.Assembly.GetExecutingAssembly().Location, data = Environment.GetEnvironmentVariable("BOMBERMAN_KART_DATA");
        if (Path.GetFileName(me) == "ps2run.exe") {
            Application.Run(new Game(args));
            return 0;
        }
        string game = Path.Combine(data, @"cache\setup\0123456789abcdef0123\build\ps2run.exe");
        if (!File.Exists(game)) {
            foreach (string line in new[] {"progress 0.05 Compiling the game, 1 of 3", "progress 0.50 Compiling the game, 2 of 3", "139 vector programs ready", "Graphics card ready"}) {
                Console.WriteLine(line);
                Thread.Sleep(400);
            }
            Directory.CreateDirectory(Path.GetDirectoryName(game));
            File.Copy(me, game);
        }
        string log = Path.Combine(Directory.CreateDirectory(Path.Combine(data, "logs")).FullName, DateTime.Now.ToString("yyyyMMdd-HHmmss") + ".log");
        Func<string, string> option = name => { int i = Array.IndexOf(args, name); return i < 0 ? null : args[i + 1]; };
        var start = new ProcessStartInfo(game, (args.Contains("--fullscreen") ? "--fullscreen" : "--window") + " " + option("--hz")) {UseShellExecute = false, RedirectStandardError = true, WorkingDirectory = data};
        start.EnvironmentVariables["PS2_KEYS"] = Path.Combine(data, "keys.ini");
        if (option("--vsync") != null) start.EnvironmentVariables["PS2_PRESENT_MODE"] = option("--vsync") == "on" ? "fifo" : "immediate";
        if (option("--api") != null) start.EnvironmentVariables["PS2_GPU_BACKEND"] = option("--api");
        using (var writer = new StreamWriter(new FileStream(log, FileMode.Create, FileAccess.Write, FileShare.ReadWrite)) {AutoFlush = true})
        using (var run = Process.Start(start)) {
            Console.WriteLine("Session log: " + log);
            string line;
            while ((line = run.StandardError.ReadLine()) != null) writer.WriteLine(line);
            run.WaitForExit();
            return run.ExitCode;
        }
    }
}
