# The folder choice (packaging\GameFolder.cs, the same file as in my engine ps2nr), built by the C# compiler that Windows PowerShell 5.1 has and tried on real folders with
# made-up files. Its window is really opened, and a timer operates it. No game. Run: powershell -NoProfile -File tests\game_folder.ps1
$ErrorActionPreference = 'Stop'
$test = @'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Windows.Forms;

public static class GameFolderTest {
    static int failed;
    const string Name = "Some Game", Card = "SomeGame.ps2";
    static string home, local, program;  // stand-ins for the player's computer: everything, AppData\Local, and where the program lies

    static void Check(bool ok, string what, string more = "") {
        if (!ok) ++failed;
        Console.WriteLine((ok ? "ok   " : "FAIL ") + what + (ok ? "" : ": " + more));
    }

    static GameFolder New(long needed = 1 << 20, string from = null) {
        return new GameFolder("Some Game Recomp", Name, needed, 1 << 20, "cache", Card, "keys.ini", "disc.txt") {Card = Card, Local = local, Program = from ?? program};
    }

    static void Write(string file, string text) {
        Directory.CreateDirectory(Path.GetDirectoryName(file));
        File.WriteAllText(file, text);
    }

    // What a game leaves after some playing
    static string Play(string folder) {
        Write(Path.Combine(folder, Card), new string('c', 300000));
        Write(Path.Combine(folder, "keys.ini"), "fullscreen = on\n");
        Write(Path.Combine(folder, @"states\quick 1.state"), "state");
        Write(Path.Combine(folder, @"cache\setup\game.dll"), "compiled");
        Write(Path.Combine(folder, @"cache\portable\python\python.exe"), "tool");
        Write(Path.Combine(folder, "my disc.iso"), "disc");
        Write(Path.Combine(folder, "disc.txt"), Path.Combine(folder, "my disc.iso"));
        return Tree(folder);
    }

    static string Tree(string folder) {
        if (!Directory.Exists(folder)) return "nothing";
        return string.Join("\n", Directory.GetFiles(folder, "*", SearchOption.AllDirectories).OrderBy(file => file, StringComparer.Ordinal)
            .Select(file => file.Substring(folder.Length) + " = " + File.ReadAllText(file).Replace(folder, "HERE").GetHashCode()));
    }

    static T Get<T>(Form form, string name) where T : Control { return (T)form.Controls.Find(name, true).Single(); }

    static string Ask(GameFolder folder, string from, Action<Form> act) {
        Exception fault = null;
        using (var timer = new Timer {Interval = 100}) {
            timer.Tick += (s, e) => {
                if (Application.OpenForms.Count == 0) return;
                timer.Stop();
                Form form = Application.OpenForms[0];
                try { act(form); } catch (Exception wrong) { fault = wrong; }
                if (form.Visible && form.DialogResult == DialogResult.None) Get<Button>(form, "cancel").PerformClick();
            };
            timer.Start();
            string result = folder.Ask(from);
            if (fault != null) throw fault;
            return result;
        }
    }

    static string Error(Action act) {
        try { act(); } catch (IOException e) { return e.Message; }
        return "";
    }

    static void FirstStart() {
        string beside = Path.Combine(program, Name), usual = Path.Combine(local, Name), note = usual + ".txt";
        GameFolder folder = New();
        Check(folder.Find(true) == null, "nothing is there before the first start");
        // The test itself runs from the temporary files, which is no place to stay.
        Check(folder.Suggested() == usual, "a program among the temporary files suggests the usual place", folder.Suggested());
        string chosen = Ask(folder, null, form => {
            var place = Get<TextBox>(form, "place");
            var use = Get<Button>(form, "use");
            var state = Get<Label>(form, "state");
            Check(place.Text == usual && use.Enabled && state.Text.Contains("Folder: " + usual), "the window shows it", state.Text);
            Check(form.AcceptButton == use && form.CancelButton == Get<Button>(form, "cancel"), "Enter takes it and Escape cancels");
            foreach (Control one in form.Controls) {
                Size need = one.GetPreferredSize(new Size(one is Label ? one.Width : 0, 0));
                Check(one is TextBox || (need.Width <= one.Width && need.Height <= one.Height + 4), "the text fits: " + one.Name, need + " in " + one.Size);
                Check(form.ClientRectangle.Contains(one.Bounds), "and is inside the window");
            }
            foreach (var bad in new[] {@"\\server\share\x|drive with a letter", home + @"\a;b|; or %", home + @"\" + new string('x', 120) + "|too long", "|"}) {
                place.Text = bad.Split('|')[0];
                Check(!use.Enabled && state.Text.Contains(bad.Split('|')[1]) && state.Text.Length > 0, "not possible: " + (place.Text.Length > 60 ? "a long path" : place.Text), state.Text);
            }
            Write(Path.Combine(home, @"Pictures\photo.jpg"), "not ours");
            place.Text = Path.Combine(home, "Pictures");
            Check(use.Enabled && state.Text.Contains("Folder: " + Path.Combine(home, "Pictures", Name)), "among other files it gets a folder of its own", state.Text);
        });
        Check(chosen == null && !Directory.Exists(usual) && !File.Exists(note) && Directory.GetFileSystemEntries(Path.Combine(home, "Pictures")).Length == 1, "cancelled, it leaves nothing behind");
        chosen = Ask(folder, null, form => { Get<TextBox>(form, "place").Text = "\"" + Path.Combine(home, @"Games\new\Some") + "\""; Get<Button>(form, "use").PerformClick(); });
        Check(chosen == Path.Combine(home, @"Games\new\Some"), "a new folder can be typed", chosen);
        Ask(New(1L << 60), null, form => Check(!Get<Button>(form, "use").Enabled && Get<Label>(form, "state").Text.StartsWith("Too little space: "), "too little space is said", Get<Label>(form, "state").Text));

        Write(Path.Combine(chosen, "keys.ini"), "");
        folder.Remember(chosen);
        Check(New(1, Path.Combine(home, "another place")).Find(true) == chosen, "a newer program in another place finds the folder");
        Play(beside);
        Check(folder.Find(false) == beside && File.ReadAllText(note).Trim() == chosen, "one beside the program comes first");
        Check(folder.Find(true) == beside && File.ReadAllText(note).Trim() == beside, "and is remembered");
        folder.Remember(usual);
        Check(!File.Exists(note), "the usual place needs no note");
        Directory.Delete(beside, true);
        Write(Path.Combine(home, @"Other Game\OtherGame.ps2"), "card");
        Write(Path.Combine(home, @"Other Game\keys.ini"), "");
        folder.Remember(Path.Combine(home, "Other Game"));
        Check(folder.Find(true) == null, "the folder of another game of this kind is never taken");
        Ask(folder, null, form => {
            Get<TextBox>(form, "place").Text = Path.Combine(home, "Other Game");
            Check(!Get<Button>(form, "use").Enabled && Get<Label>(form, "state").Text == "These are the files of another game: " + Path.Combine(home, "Other Game"), "nor chosen by mistake",
                Get<Label>(form, "state").Text);
            Get<TextBox>(form, "place").Text = Path.Combine(home, @"Other Game\states\deep");
            Check(!Get<Button>(form, "use").Enabled && Get<Label>(form, "state").Text.Contains("another game"), "nor a folder inside it: deleted or moved with it, this game would be gone", Get<Label>(form, "state").Text);
        });
        Write(Path.Combine(home, @"Not Played\About this folder.txt"), "Other Game Recomp\r\n\r\nEverything");
        Write(Path.Combine(home, @"Not Played\cache\setup\x"), "");
        folder.Remember(Path.Combine(home, "Not Played"));
        Check(folder.Find(true) == null, "a game that was only set up has no memory card yet; its own text says whose it is");
        Write(Path.Combine(home, @"Not Played\About this folder.txt"), "Some Game Recomp\r\n\r\nEverything");
        Check(folder.Find(true) == Path.Combine(home, "Not Played"), "and this game finds its own folder by the same rule");
        string error = Error(() => folder.Move(Path.Combine(home, "Not Played"), Path.Combine(home, "Other Game"), line => {}));
        Check(error.Contains("another game") && File.Exists(Path.Combine(home, @"Not Played\cache\setup\x")) && Directory.GetFileSystemEntries(Path.Combine(home, "Other Game")).Length == 2, "nothing is moved into another game's folder", error);
        Write(Path.Combine(home, @"Emulator\memcards\Mcd001.ps2"), "card");
        Ask(folder, null, form => {
            Get<TextBox>(form, "place").Text = Path.Combine(home, @"Emulator\memcards");
            Check(Get<Button>(form, "use").Enabled && Get<Label>(form, "state").Text.Contains("Folder: " + Path.Combine(home, @"Emulator\memcards", Name)), "beside the memory cards of an emulator it gets a folder of its own",
                Get<Label>(form, "state").Text);
        });
        // a player renamed the memory card: the text with this game's title says whose folder it is
        string renamed = Path.Combine(home, "Renamed Card");
        Write(Path.Combine(renamed, "old card.ps2"), "saves");
        Write(Path.Combine(renamed, "keys.ini"), "");
        folder.Remember(renamed);
        Check(folder.Find(true) == null, "only another memory card and no text: not taken");
        Write(Path.Combine(renamed, "About this folder.txt"), "Some Game Recomp\r\n\r\nmore");
        Check(folder.Find(true) == renamed, "a renamed memory card does not make the own folder a foreign one");
        Write(Path.Combine(renamed, "About this folder.txt"), "Other Game Recomp\r\n\r\nmore");
        Check(folder.Find(true) == null, "but the title of another game does");
        Directory.Delete(renamed, true);
        string older = Path.Combine(home, "older", Name);
        Write(Path.Combine(older, "old card.ps2"), "saves");
        Write(Path.Combine(older, "keys.ini"), "");
        folder.Remember(older);
        Check(folder.Find(true) == older, "a folder of a version that wrote no text yet is known by its name");
        Write(Path.Combine(older, "About this folder.txt"), "Other Game Recomp\r\n\r\nmore");
        Check(folder.Find(true) == null, "but the title counts before the name");
        Directory.Delete(Path.GetDirectoryName(older), true);

        // The suggestion, with the temporary files somewhere else for a moment
        string temporary = Environment.GetEnvironmentVariable("TMP");
        Directory.CreateDirectory(Path.Combine(home, "tmp"));
        Environment.SetEnvironmentVariable("TMP", Path.Combine(home, "tmp"));
        try {
            Check(New().Suggested() == beside, "a program that stays where it is suggests the folder beside it", New().Suggested());
            Check(New(1, Path.Combine(home, "Other Game")).Suggested() == usual, "but not inside another game's folder");
        } finally { Environment.SetEnvironmentVariable("TMP", temporary); }
        File.Delete(note);
    }

    static void Moving() {
        string from = Path.Combine(home, "old place"), to = Path.Combine(home, "new place"), before = Play(from), error;
        var said = new List<string>();
        GameFolder folder = New();
        folder.Remember(from);
        Ask(folder, from, form => {
            Check(Get<Label>(form, "text").Text.Contains(from) && Get<Button>(form, "use").Text == "Move the files", "the window for moving names the old folder");
            Get<TextBox>(form, "place").Text = from;
            Check(!Get<Button>(form, "use").Enabled && Get<Label>(form, "state").Text.Contains("already there"), "not to the same place", Get<Label>(form, "state").Text);
            Get<TextBox>(form, "place").Text = Path.Combine(from, "inside");
            Check(!Get<Button>(form, "use").Enabled, "and not into itself", Get<Label>(form, "state").Text);
        });
        Write(Path.Combine(from, @"cache\setup\setup.lock"), "lock");
        before = Tree(from);
        using (var held = new FileStream(Path.Combine(from, @"cache\setup\setup.lock"), FileMode.Open, FileAccess.ReadWrite, FileShare.ReadWrite)) {
            held.Lock(0, 1);
            error = Error(() => folder.Move(from, to, said.Add));
            held.Unlock(0, 1);
        }
        Check(error.Contains("still running") && Tree(from) == before && !Directory.Exists(to), "while the setup or the game runs nothing moves", error);
        string game = Path.Combine(from, @"cache\setup\game.exe");
        using (var compiler = new Microsoft.CSharp.CSharpCodeProvider()) {
            var built = compiler.CompileAssemblyFromSource(new System.CodeDom.Compiler.CompilerParameters(new string[0], game) {GenerateExecutable = true}, "class Game { static void Main() { System.Threading.Thread.Sleep(60000); } }");
            Check(!built.Errors.HasErrors, "a program that only waits stands in for the game");
        }
        using (Process run = Process.Start(new ProcessStartInfo(game) {UseShellExecute = false, CreateNoWindow = true})) {
            error = Error(() => folder.Move(from, to, said.Add));
            run.Kill();
            run.WaitForExit();
        }
        for (int i = 0; i < 50 && File.Exists(game); ++i) try { File.Delete(game); } catch (Exception) { System.Threading.Thread.Sleep(100); }
        Check(error.Contains("still running") && Tree(from) == before && !Directory.Exists(to), "nor while only the game itself is left", error);
        using (new FileStream(Path.Combine(from, @"states\quick 1.state"), FileMode.Open, FileAccess.Read, FileShare.None)) error = Error(() => folder.Move(from, to, said.Add));
        Check(error.Length > 0 && Tree(from) == before && !Directory.Exists(to) && folder.Find(true) == from, "a file that cannot be read: the old folder stays and counts", error);

        // a move that was cut off: the copy is not complete, the original is
        Write(Path.Combine(to, "unfinished move.txt"), "");
        Write(Path.Combine(to, Card), "half");
        folder.Remember(to);
        Check(folder.Find(true) == null, "a half copy is no installation");
        folder.Remember(from);
        Check(folder.Move(from, to, said.Add) == to && Tree(to) == before && !Directory.Exists(from), "the next try finishes it, and everything arrives", Tree(to) + "\n" + before);
        Check(File.ReadAllText(Path.Combine(to, "disc.txt")) == Path.Combine(to, "my disc.iso"), "the disc image in the folder is found there");
        Check(folder.Find(true) == to, "and the new folder counts");

        // to another drive: a letter for a folder, which Windows treats as a drive of its own
        string letter = "QRSTUVWXYZ".Select(c => c + ":").First(d => !Directory.Exists(d + "\\")), behind = Path.Combine(home, "other drive");
        Directory.CreateDirectory(behind);
        Subst(letter + " \"" + behind + "\"");
        try {
            string there = letter + @"\Some Game";
            Check(Directory.Exists(letter + "\\"), "there is another drive " + letter);
            Check(folder.Move(to, letter + "\\", said.Add) == there && Tree(there) == before && !Directory.Exists(to), "everything arrives on another drive, in a folder of its own", Tree(there));
            Check(folder.Find(true) == there && folder.Move(there, to, said.Add) == to && Tree(to) == before && !Directory.Exists(there), "and comes back");
        } finally { Subst(letter + " /d"); }
        Check(said.Contains("Moving the build tools and the compiled game") && said.Contains("Deleting the old folder"), "it says what it does", string.Join(" | ", said));
    }

    static void Subst(string options) {
        using (Process run = Process.Start(new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "subst.exe"), options) {UseShellExecute = false, CreateNoWindow = true})) run.WaitForExit();
    }

    static void Temporary() {
        string data = Path.Combine(home, "data"), all = Path.Combine(data, @"cache\temp");
        IDisposable first, second;
        string one = GameFolder.Temporary(data, out first), lost = Path.Combine(all, "lost"), fresh = Path.Combine(all, "fresh");
        Write(Path.Combine(lost, "running"), "");  // as a start leaves it that was ended by force
        Write(Path.Combine(lost, "big file"), "");
        Directory.CreateDirectory(fresh);
        string two = GameFolder.Temporary(data, out second);
        Check(one != two && Directory.Exists(one) && Directory.Exists(two), "two starts have temporary folders of their own");
        Check(!Directory.Exists(lost) && Directory.Exists(fresh), "what a start left that was ended by force goes away, one that is just beginning stays");
        first.Dispose();
        second.Dispose();
    }

    public static int Run() {
        foreach (var part in new Action[] {FirstStart, Moving, Temporary}) {
            home = Path.Combine(GameFolder.Long(Path.GetTempPath()), "gf " + Guid.NewGuid().ToString("N").Substring(0, 6));
            local = Path.Combine(home, "Local");
            program = Path.Combine(home, "program");
            Directory.CreateDirectory(local);
            Directory.CreateDirectory(program);
            try { part(); } finally { Directory.Delete(home, true); }
        }
        Console.WriteLine("game folder: " + failed + " failed");
        return failed;
    }
}
'@
$folder = Join-Path ([IO.Path]::GetTempPath()) ("game folder " + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $folder | Out-Null
try {
    $file = Join-Path $folder 'Test.cs'
    [IO.File]::WriteAllText($file, $test)
    Add-Type -Path (Join-Path $PSScriptRoot '..\packaging\GameFolder.cs'), $file -ReferencedAssemblies System, System.Core, System.Drawing, System.Windows.Forms
} finally {
    Remove-Item -Recurse -LiteralPath $folder
}
if ([GameFolderTest]::Run()) { exit 1 }
