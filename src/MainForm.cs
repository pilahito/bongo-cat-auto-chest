using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using Microsoft.Win32;

namespace BongoClaim
{
    public sealed class MainForm : Form
    {
        private readonly Color Ink = Color.FromArgb(15, 22, 30), PanelColor = Color.FromArgb(29, 40, 51), Mint = Color.FromArgb(144, 236, 195), Muted = Color.FromArgb(168, 185, 196);
        private TextBox folder;
        private Label status, fingerprint;
        private Button inspect, install, restore, browse, startup, steamCommand;
        private bool isBusy;

        private Label activity;
        private Label installedBadge;

        public MainForm()
        {
            Text = "Bongo Cat Auto Chest · Centro de control";
            ClientSize = new Size(720, 790);
            MinimumSize = new Size(736, 829);
            MaximumSize = new Size(736, 829);
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Ink;
            ForeColor = Color.White;
            Font = new Font("Segoe UI", 10);
            AutoScaleMode = AutoScaleMode.Dpi;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
            
            // Encabezado: el contenido importante está visible sin desplazamiento.
            var hero = new Panel { BackColor = Color.FromArgb(30, 43, 53) };
            hero.SetBounds(18, 18, 684, 115);
            Controls.Add(hero);
            var cat = TextLabel("ฅ", 34, Mint);
            cat.SetBounds(20, 16, 55, 60);
            hero.Controls.Add(cat);
            var brand = TextLabel("Bongo Cat Auto Chest", 20, Color.White);
            brand.Font = new Font("Segoe UI", 20, FontStyle.Bold);
            brand.SetBounds(83, 15, 455, 35);
            hero.Controls.Add(brand);
            var subtitle = TextLabel("Centro de control · Cofres automáticos y restauración segura", 9, Muted);
            subtitle.SetBounds(85, 58, 555, 22);
            hero.Controls.Add(subtitle);
            var version = TextLabel("UI 1.21", 9, Mint);
            version.Font = new Font("Segoe UI", 9, FontStyle.Bold);
            version.SetBounds(585, 19, 80, 22);
            hero.Controls.Add(version);
            var strap = TextLabel("LOCAL  •  REVERSIBLE  •  SIN MACROS", 8, Mint);
            strap.SetBounds(85, 85, 480, 20);
            hero.Controls.Add(strap);

            var game = MakeSection(18, 148, 684, 128, "1  ·  LOCALIZA BONGO CAT", "Elige la carpeta que contiene BongoCat.exe");
            folder = new TextBox
            {
                BackColor = Color.FromArgb(19, 27, 35),
                ForeColor = Color.White,
                BorderStyle = BorderStyle.FixedSingle,
                AccessibleName = "Carpeta donde se instaló Bongo Cat"
            };
            folder.SetBounds(17, 74, 522, 30);
            folder.TextChanged += delegate { if (!isBusy) CheckGame(); };
            game.Controls.Add(folder);
            browse = MakeButton("Examinar", false, delegate
            {
                using (var dialog = new FolderBrowserDialog
                {
                    Description = "Selecciona la carpeta que contiene BongoCat.exe",
                    SelectedPath = Directory.Exists(folder.Text) ? folder.Text : ""
                })
                    if (dialog.ShowDialog(this) == DialogResult.OK)
                    {
                        folder.Text = dialog.SelectedPath;
                        CheckGame();
                    }
            });
            browse.SetBounds(550, 72, 117, 34);
            game.Controls.Add(browse);

            var compat = MakeSection(18, 286, 684, 129, "2  ·  ESTADO DE COMPATIBILIDAD", "Solo instalamos en versiones verificadas");
            installedBadge = TextLabel("SIN COMPROBAR", 9, Muted);
            installedBadge.Font = new Font("Segoe UI", 9, FontStyle.Bold);
            installedBadge.SetBounds(505, 13, 165, 22);
            installedBadge.TextAlign = ContentAlignment.MiddleRight;
            compat.Controls.Add(installedBadge);
            status = TextLabel("Localizando y comprobando el juego…", 11, Color.White);
            status.SetBounds(17, 61, 647, 38);
            compat.Controls.Add(status);
            fingerprint = TextLabel("", 8, Muted);
            fingerprint.SetBounds(17, 104, 650, 18);
            compat.Controls.Add(fingerprint);

            var actions = MakeSection(18, 425, 684, 142, "3  ·  INSTALAR O RESTAURAR", "Cierra el juego antes de aplicar cambios");
            inspect = MakeButton("Comprobar", false, delegate { CheckGame(); });
            inspect.SetBounds(17, 66, 144, 45);
            actions.Controls.Add(inspect);
            install = MakeButton("Instalar mod", true, delegate { RunChange(false); });
            install.SetBounds(171, 66, 304, 45);
            actions.Controls.Add(install);
            restore = MakeButton("Restaurar original", false, delegate { RunChange(true); });
            restore.SetBounds(485, 66, 182, 45);
            actions.Controls.Add(restore);

            var automation = MakeSection(18, 577, 684, 137, "4  ·  INICIO AUTOMÁTICO", "Elige cómo comprobar la instalación");
            steamCommand = MakeButton("Copiar comando Steam", false, delegate { CopySteamCommand(); });
            steamCommand.SetBounds(17, 63, 310, 42);
            automation.Controls.Add(steamCommand);
            startup = MakeButton("Activar reparación Windows", false, delegate { RunStartupChange(); });
            startup.SetBounds(339, 63, 328, 42);
            automation.Controls.Add(startup);

            activity = TextLabel("Controles dentro del juego: Ajustes > General · Atajos F7/F9/F10", 9, Muted);
            activity.SetBounds(23, 725, 670, 22);
            Controls.Add(activity);
            var github = new LinkLabel
            {
                Text = "GitHub · Código abierto ↗",
                LinkColor = Mint,
                ActiveLinkColor = Color.White,
                VisitedLinkColor = Mint,
                BackColor = Ink,
                Font = new Font("Segoe UI", 9),
                AutoSize = true
            };
            github.SetBounds(23, 754, 260, 20);
            Controls.Add(github);
            github.LinkClicked += delegate { Process.Start("https://github.com/pilahito/bongo-cat-auto-chest"); };
            var foot = TextLabel("Tus fichas reales · Copia de seguridad antes de instalar", 8, Muted);
            foot.TextAlign = ContentAlignment.MiddleRight;
            foot.SetBounds(320, 752, 380, 20);
            Controls.Add(foot);

            Shown += delegate { folder.Text = FindGame(); CheckGame(); };
            FormClosing += delegate(object sender, FormClosingEventArgs e) { if (isBusy) e.Cancel = true; };
        }

        private Panel MakeSection(int x, int y, int width, int height, string heading, string subheading)
        {
            var panel = new Panel { BackColor = PanelColor };
            panel.SetBounds(x, y, width, height);
            Controls.Add(panel);
            var title = TextLabel(heading, 10, Mint);
            title.Font = new Font("Segoe UI", 10, FontStyle.Bold);
            title.SetBounds(17, 12, 465, 23);
            panel.Controls.Add(title);
            var description = TextLabel(subheading, 9, Muted);
            description.SetBounds(17, 37, width - 34, 20);
            panel.Controls.Add(description);
            return panel;
        }

        private Label TextLabel(string text, float size, Color color) { return new Label { Text = text, ForeColor = color, Font = new Font("Segoe UI", size), AutoSize = false }; }
        private Button MakeButton(string text, bool primary, EventHandler click)
        {
            var result = new Button { Text = text, BackColor = primary ? Mint : PanelColor, ForeColor = primary ? Ink : Color.White, FlatStyle = FlatStyle.Flat, Cursor = Cursors.Hand, Font = new Font("Segoe UI", 10, primary ? FontStyle.Bold : FontStyle.Regular) };
            result.FlatAppearance.BorderSize = 0; result.Click += click; return result;
        }

        private void Busy(bool busy) { isBusy = busy; foreach (var c in new Control[] { folder, browse, inspect, install, restore, startup, steamCommand }) c.Enabled = !busy; UseWaitCursor = busy; }

        private void CheckGame()
        {
            if (isBusy) return;
            try
            {
                var result = PatchEngine.Inspect(PatchEngine.GameAssembly(folder.Text));
                status.Text = result.Message; status.ForeColor = result.Supported ? Color.White : Color.FromArgb(255, 195, 154);
                installedBadge.Text = !result.Supported ? "NO COMPATIBLE" : result.Installed ? "MOD INSTALADO" : "LISTO PARA INSTALAR";
                installedBadge.ForeColor = result.Supported ? Mint : Color.FromArgb(255, 195, 154);
                fingerprint.Text = result.Hash == null ? "" : "HUELLA DE VERSIÓN  " + result.Hash.Substring(0, 16).ToUpperInvariant();
                install.Text = result.Installed ? (result.OwnedTokenControls ? "Mod instalado ✓" : "Actualizar mod") : "Instalar mod";
                install.Enabled = result.Supported && (!result.Installed || !result.OwnedTokenControls);
                restore.Enabled = File.Exists(Path.Combine(folder.Text, ".bongo-claim", "install.json"));
                startup.Text = StartupLauncher.EnabledFor(folder.Text) ? "Desactivar reparación Windows" : "Activar reparación Windows";
                startup.Enabled = StartupLauncher.EnabledFor(folder.Text) || (result.Supported && result.OwnedTokenControls);
                steamCommand.Enabled = result.Supported && result.OwnedTokenControls;
            }
            catch (Exception ex) { status.Text = ex.Message; status.ForeColor = Color.FromArgb(255, 195, 154); installedBadge.Text = "ERROR"; installedBadge.ForeColor = status.ForeColor; install.Enabled = false; restore.Enabled = false; startup.Enabled = false; steamCommand.Enabled = false; }
        }

        private void RunChange(bool undo)
        {
            if (isBusy) return;
            string root = folder.Text;
            Busy(true); status.Text = undo ? "Verificando la copia y restaurando el original…" : "Verificando el juego, guardando una copia e instalando los controles…";
            var worker = new BackgroundWorker();
            worker.DoWork += delegate(object sender, DoWorkEventArgs e)
            {
                if (undo) { PatchEngine.EnsureGameClosed(root); StartupLauncher.DisableSteamGuard(root); StartupLauncher.Disable(root); e.Result = PatchEngine.Restore(root); }
                else e.Result = PatchEngine.Install(root, true);
            };
            worker.RunWorkerCompleted += delegate(object sender, RunWorkerCompletedEventArgs e)
            {
                Busy(false); CheckGame();
                status.Text = e.Error == null ? (string)e.Result : e.Error.Message;
                status.ForeColor = e.Error == null ? Mint : Color.FromArgb(255, 195, 154);
                worker.Dispose();
            };
            worker.RunWorkerAsync();
        }

        private void CopySteamCommand()
        {
            if (isBusy) return;
            try
            {
                var command = StartupLauncher.PrepareSteamLaunchCommand(folder.Text);
                Clipboard.SetText(command);
                status.Text = "Copiado. En Steam: Bongo Cat > Propiedades > General > Opciones de lanzamiento. Pega el comando una vez.";
                status.ForeColor = Mint;
            }
            catch (Exception ex) { status.Text = ex.Message; status.ForeColor = Color.FromArgb(255, 195, 154); }
        }
        private void RunStartupChange()
        {
            if (isBusy) return;
            string root = folder.Text;
            bool disable = StartupLauncher.EnabledFor(root);
            Busy(true); status.Text = disable ? "Restaurando la configuración anterior de inicio…" : "Guardando el inicio automático y comprobando los controles…";
            var worker = new BackgroundWorker();
            worker.DoWork += delegate(object sender, DoWorkEventArgs e) { e.Result = disable ? StartupLauncher.Disable(root) : StartupLauncher.Enable(root); };
            worker.RunWorkerCompleted += delegate(object sender, RunWorkerCompletedEventArgs e)
            {
                Busy(false); CheckGame();
                status.Text = e.Error == null ? (string)e.Result : e.Error.Message;
                status.ForeColor = e.Error == null ? Mint : Color.FromArgb(255, 195, 154);
                worker.Dispose();
            };
            worker.RunWorkerAsync();
        }
        public static string FindGame()
        {
            foreach (var process in Process.GetProcessesByName("BongoCat"))
            {
                using (process) { try { return Path.GetDirectoryName(process.MainModule.FileName); } catch { } }
            }
            var libraries = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var keyPath in new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam", @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam" })
            {
                var steam = Registry.GetValue(keyPath, "SteamPath", null) as string ?? Registry.GetValue(keyPath, "InstallPath", null) as string;
                if (!String.IsNullOrEmpty(steam)) libraries.Add(steam);
            }
            libraries.Add(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Steam"));
            foreach (var steam in libraries.ToArray())
            {
                var file = Path.Combine(steam, "steamapps", "libraryfolders.vdf");
                if (!File.Exists(file)) continue;
                foreach (Match match in Regex.Matches(File.ReadAllText(file), "\"path\"\\s*\"([^\"]+)\"")) libraries.Add(match.Groups[1].Value.Replace(@"\\", @"\"));
            }
            foreach (var library in libraries)
            {
                var game = Path.Combine(library, "steamapps", "common", "BongoCat");
                if (File.Exists(Path.Combine(game, "BongoCat.exe"))) return game;
            }
            return "";
        }
    }
}
