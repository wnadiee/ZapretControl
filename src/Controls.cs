using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Windows.Forms;
namespace ZapretControl
{
    internal static class Ui
    {
        public static readonly Color Bg = Color.FromArgb(11, 13, 20);
        public static readonly Color Card = Color.FromArgb(17, 20, 28);
        public static readonly Color Input = Color.FromArgb(14, 17, 24);
        public static readonly Color Raised = Color.FromArgb(26, 30, 40);
        public static readonly Color Hover = Color.FromArgb(33, 38, 50);
        public static readonly Color Line = Color.FromArgb(35, 40, 54);
        public static readonly Color LineSoft = Color.FromArgb(27, 31, 42);
        public static readonly Color Text = Color.FromArgb(238, 240, 245);
        public static readonly Color TextDim = Color.FromArgb(163, 169, 184);
        public static readonly Color Muted = Color.FromArgb(122, 130, 150);
        public static readonly Color Green = Color.FromArgb(76, 195, 138);
        public static readonly Color Red = Color.FromArgb(229, 72, 77);
        public static readonly Color Yellow = Color.FromArgb(217, 164, 65);
        public static readonly Color Primary = Color.FromArgb(238, 240, 245);
        public static Font Display(float size)
        {
            return new Font("Bahnschrift SemiBold", size, FontStyle.Regular, GraphicsUnit.Point);
        }
        public static Font Body(float size, bool semibold)
        {
            return new Font(semibold ? "Segoe UI Semibold" : "Segoe UI", size, FontStyle.Regular, GraphicsUnit.Point);
        }
        public static Font Mono(float size)
        {
            return new Font("Cascadia Mono", size, FontStyle.Regular, GraphicsUnit.Point);
        }
        public static GraphicsPath RoundRect(Rectangle r, int radius)
        {
            var path = new GraphicsPath();
            int d = radius * 2;
            if (d <= 0)
            {
                path.AddRectangle(r);
                return path;
            }
            if (d > r.Width) d = r.Width;
            if (d > r.Height) d = r.Height;
            path.AddArc(r.Left, r.Top, d, d, 180, 90);
            path.AddArc(r.Right - d, r.Top, d, d, 270, 90);
            path.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            path.AddArc(r.Left, r.Bottom - d, d, d, 90, 90);
            path.CloseFigure();
            return path;
        }
        public static void RoundRegion(Control control, int radius)
        {
            if (control.Width <= 0 || control.Height <= 0) return;
            using (var path = RoundRect(new Rectangle(0, 0, control.Width, control.Height), radius))
                control.Region = new Region(path);
        }
    }
    public class PowerButton : Control
    {
        private bool _on;
        private bool _hover;
        public bool On
        {
            get { return _on; }
            set
            {
                if (_on == value) return;
                _on = value;
                Invalidate();
            }
        }
        public PowerButton()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Size = new Size(64, 64);
            Cursor = Cursors.Hand;
        }
        protected override void OnMouseEnter(EventArgs e)
        {
            base.OnMouseEnter(e);
            _hover = true;
            Invalidate();
        }
        protected override void OnMouseLeave(EventArgs e)
        {
            base.OnMouseLeave(e);
            _hover = false;
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            Color ring = _on ? Ui.Green : Ui.Line;
            Color glyph = _on ? Ui.Green : Ui.Muted;
            if (!Enabled)
            {
                ring = Ui.LineSoft;
                glyph = Color.FromArgb(84, 91, 107);
            }
            else if (_hover)
            {
                ring = _on ? Color.FromArgb(111, 219, 172) : Color.FromArgb(58, 66, 84);
                glyph = _on ? Color.FromArgb(111, 219, 172) : Ui.TextDim;
            }
            using (var fill = new SolidBrush(Ui.Input))
                g.FillEllipse(fill, 0, 0, Width - 1, Height - 1);
            using (var pen = new Pen(ring, 2f))
                g.DrawEllipse(pen, 1f, 1f, Width - 3f, Height - 3f);
            using (var pen = new Pen(Ui.LineSoft, 1f))
                g.DrawEllipse(pen, 6f, 6f, Width - 13f, Height - 13f);
            int cx = Width / 2;
            int cy = Height / 2;
            using (var pen = new Pen(glyph, 2.4f))
            {
                pen.StartCap = LineCap.Round;
                pen.EndCap = LineCap.Round;
                g.DrawArc(pen, cx - 9, cy - 9, 18, 18, -55, 290);
                g.DrawLine(pen, cx, cy - 13, cx, cy - 3);
            }
        }
    }
    public class Dot : Control
    {
        private Color _color;
        public Color Color
        {
            get { return _color; }
            set { _color = value; Invalidate(); }
        }
        public Dot()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Size = new Size(10, 10);
            _color = Ui.Muted;
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            using (var ring = new SolidBrush(Color.FromArgb(7, 9, 14)))
                g.FillEllipse(ring, 0, 0, Width - 1, Height - 1);
            using (var brush = new SolidBrush(_color))
                g.FillEllipse(brush, 2, 2, Width - 5, Height - 5);
        }
    }
    public class ToggleSwitch : Control
    {
        private bool _checked;
        private bool _hover;
        public event EventHandler CheckedChanged;
        public ToggleSwitch()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Size = new Size(48, 24);
            Cursor = Cursors.Hand;
        }
        public bool Checked
        {
            get { return _checked; }
            set
            {
                if (_checked == value) return;
                _checked = value;
                Invalidate();
                var handler = CheckedChanged;
                if (handler != null) handler(this, EventArgs.Empty);
            }
        }
        protected override void OnClick(EventArgs e)
        {
            base.OnClick(e);
            Checked = !Checked;
        }
        protected override void OnMouseEnter(EventArgs e)
        {
            base.OnMouseEnter(e);
            _hover = true;
            Invalidate();
        }
        protected override void OnMouseLeave(EventArgs e)
        {
            base.OnMouseLeave(e);
            _hover = false;
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            var track = new Rectangle(0, 1, Width - 1, Height - 3);
            Color fill = _checked ? Color.FromArgb(22, 58, 43) : Ui.Input;
            Color border = _checked ? Color.FromArgb(46, 107, 78) : (_hover ? Color.FromArgb(58, 66, 84) : Ui.Line);
            using (var path = Ui.RoundRect(track, track.Height / 2))
            {
                using (var brush = new SolidBrush(Enabled ? fill : Ui.Input))
                    g.FillPath(brush, path);
                using (var pen = new Pen(Enabled ? border : Ui.LineSoft, 1f))
                    g.DrawPath(pen, path);
            }
            int knob = track.Height - 4;
            int kx = _checked ? track.Right - knob - 2 : track.Left + 2;
            int ky = track.Top + 2;
            using (var brush = new SolidBrush(Enabled ? (_checked ? Ui.Green : Ui.Muted) : Color.FromArgb(84, 91, 107)))
                g.FillEllipse(brush, kx, ky, knob, knob);
        }
    }
    public class StatusPill : Control
    {
        private bool _active;
        public bool Active
        {
            get { return _active; }
            set
            {
                if (_active == value) return;
                _active = value;
                Invalidate();
            }
        }
        public StatusPill()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            Size = new Size(172, 30);
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            Color fill = _active ? Color.FromArgb(18, 26, 22) : Ui.Card;
            Color border = _active ? Color.FromArgb(36, 64, 47) : Ui.Line;
            Color dot = _active ? Ui.Green : Ui.Muted;
            Color textColor = _active ? Ui.Text : Ui.Muted;
            var rect = new Rectangle(0, 0, Width - 1, Height - 1);
            using (var path = Ui.RoundRect(rect, 8))
            {
                using (var brush = new SolidBrush(fill))
                    g.FillPath(brush, path);
                using (var pen = new Pen(border, 1f))
                    g.DrawPath(pen, path);
            }
            using (var brush = new SolidBrush(Color.FromArgb(7, 9, 14)))
                g.FillEllipse(brush, 13, Height / 2 - 4, 8, 8);
            using (var brush = new SolidBrush(dot))
                g.FillEllipse(brush, 14, Height / 2 - 3, 6, 6);
            string text = _active ? Loc.S("Активен", "Active") : Loc.S("Выключен", "Inactive");
            using (var font = Ui.Body(8.5f, true))
                TextRenderer.DrawText(g, text, font, new Rectangle(28, 0, Width - 36, Height), textColor,
                    TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis | TextFormatFlags.NoPrefix);
        }
    }
    public class NiceButton : Button
    {
        private bool _hover;
        private bool _down;
        public bool Accent { get; set; }
        public NiceButton()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
            ForeColor = Ui.Text;
            Cursor = Cursors.Hand;
            Font = Ui.Body(9f, true);
        }
        protected override void OnMouseEnter(EventArgs e) { base.OnMouseEnter(e); _hover = true; Invalidate(); }
        protected override void OnMouseLeave(EventArgs e) { base.OnMouseLeave(e); _hover = false; _down = false; Invalidate(); }
        protected override void OnMouseDown(MouseEventArgs e) { base.OnMouseDown(e); if (e.Button == MouseButtons.Left) { _down = true; Invalidate(); } }
        protected override void OnMouseUp(MouseEventArgs e) { base.OnMouseUp(e); _down = false; Invalidate(); }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            try { if (Parent != null) g.Clear(Parent.BackColor); } catch { }
            var rect = new Rectangle(0, 0, Width - 1, Height - 1);
            Color fill, border, textCol;
            if (Accent)
            {
                if (!Enabled) { fill = Color.FromArgb(23, 27, 37); border = Color.FromArgb(35, 40, 52); textCol = Color.FromArgb(91, 99, 116); }
                else
                {
                    fill = _down ? Color.FromArgb(216, 221, 230) : (_hover ? Color.FromArgb(250, 251, 253) : Ui.Primary);
                    border = fill;
                    textCol = Ui.Bg;
                }
            }
            else
            {
                if (!Enabled) { fill = Color.FromArgb(20, 24, 34); border = Color.FromArgb(35, 40, 52); textCol = Color.FromArgb(91, 99, 116); }
                else
                {
                    fill = _down ? Color.FromArgb(19, 23, 32) : (_hover ? Ui.Hover : Ui.Raised);
                    border = _hover ? Color.FromArgb(58, 66, 84) : Color.FromArgb(42, 48, 64);
                    textCol = Ui.Text;
                }
            }
            using (var path = Ui.RoundRect(rect, 8))
            {
                using (var brush = new SolidBrush(fill))
                    g.FillPath(brush, path);
                using (var pen = new Pen(border, 1f))
                    g.DrawPath(pen, path);
            }
            if (Focused && Enabled)
            {
                var inner = new Rectangle(2, 2, Width - 5, Height - 5);
                using (var path = Ui.RoundRect(inner, 6))
                using (var pen = new Pen(Accent ? Color.FromArgb(11, 13, 20) : Color.FromArgb(90, 99, 120), 1f))
                    g.DrawPath(pen, path);
            }
            var textRect = new Rectangle(8, 0, Math.Max(0, Width - 16), Height);
            TextRenderer.DrawText(g, Text, Font, textRect, textCol,
                TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis | TextFormatFlags.NoPrefix);
        }
    }
    public class FlatCheck : Control
    {
        private bool _checked;
        private bool _hover;
        public event EventHandler CheckedChanged;
        public bool Checked
        {
            get { return _checked; }
            set
            {
                if (_checked == value) return;
                _checked = value;
                Invalidate();
                var handler = CheckedChanged;
                if (handler != null) handler(this, EventArgs.Empty);
            }
        }
        public FlatCheck()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Size = new Size(18, 18);
            Cursor = Cursors.Hand;
        }
        protected override void OnMouseEnter(EventArgs e) { base.OnMouseEnter(e); _hover = true; Invalidate(); }
        protected override void OnMouseLeave(EventArgs e) { base.OnMouseLeave(e); _hover = false; Invalidate(); }
        protected override void OnClick(EventArgs e) { base.OnClick(e); Checked = !Checked; }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            var rect = new Rectangle(1, 1, Width - 3, Height - 3);
            using (var path = Ui.RoundRect(rect, 4))
            {
                using (var brush = new SolidBrush(Ui.Input))
                    g.FillPath(brush, path);
                using (var pen = new Pen(_checked ? Color.FromArgb(46, 107, 78) : (_hover ? Color.FromArgb(58, 66, 84) : Ui.Line), 1f))
                    g.DrawPath(pen, path);
            }
            if (_checked)
            {
                using (var pen = new Pen(Ui.Green, 1.8f))
                {
                    pen.StartCap = LineCap.Round;
                    pen.EndCap = LineCap.Round;
                    g.DrawLine(pen, 5, 9, 8, 12);
                    g.DrawLine(pen, 8, 12, 13, 5);
                }
            }
            if (Focused)
            {
                using (var path = Ui.RoundRect(new Rectangle(3, 3, Width - 7, Height - 7), 3))
                using (var pen = new Pen(Color.FromArgb(74, 83, 102), 1f))
                    g.DrawPath(pen, path);
            }
        }
    }
    public class ChevronButton : Control
    {        private bool _expanded = true;
        private bool _hover;
        public bool Expanded
        {
            get { return _expanded; }
            set
            {
                if (_expanded == value) return;
                _expanded = value;
                Invalidate();
            }
        }
        public ChevronButton()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Size = new Size(36, 32);
            Cursor = Cursors.Hand;
        }
        protected override void OnMouseEnter(EventArgs e) { base.OnMouseEnter(e); _hover = true; Invalidate(); }
        protected override void OnMouseLeave(EventArgs e) { base.OnMouseLeave(e); _hover = false; Invalidate(); }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            if (_hover)
            {
                using (var path = Ui.RoundRect(new Rectangle(0, 0, Width - 1, Height - 1), 6))
                using (var brush = new SolidBrush(Ui.Raised))
                    g.FillPath(brush, path);
            }
            int cx = Width / 2;
            int cy = Height / 2;
            using (var pen = new Pen(_hover ? Ui.Text : Ui.TextDim, 1.6f))
            {
                pen.StartCap = LineCap.Round;
                pen.EndCap = LineCap.Round;
                if (_expanded)
                {
                    g.DrawLine(pen, cx - 4, cy + 2, cx, cy - 2);
                    g.DrawLine(pen, cx, cy - 2, cx + 4, cy + 2);
                }
                else
                {
                    g.DrawLine(pen, cx - 4, cy - 2, cx, cy + 2);
                    g.DrawLine(pen, cx, cy + 2, cx + 4, cy - 2);
                }
            }
        }
    }
    public class LangToggleButton : Control
    {
        private float _pos;
        private float _target;
        private readonly Timer _anim;
        public event EventHandler Toggled;
        public LangToggleButton()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw |
                     ControlStyles.SupportsTransparentBackColor, true);
            Size = new Size(92, 30);
            Cursor = Cursors.Hand;
            _pos = _target = Loc.En ? 1f : 0f;
            _anim = new Timer();
            _anim.Interval = 15;
            _anim.Tick += delegate
            {
                float delta = _target - _pos;
                if (Math.Abs(delta) <= 0.02f) { _pos = _target; _anim.Stop(); }
                else _pos += delta * 0.35f;
                Invalidate();
            };
        }
        public bool IsEnglish { get { return _target >= 0.5f; } }
        public void Sync()
        {
            _target = Loc.En ? 1f : 0f;
            _pos = _target;
            _anim.Stop();
            Invalidate();
        }
        protected override void OnClick(EventArgs e)
        {
            base.OnClick(e);
            _target = (_target < 0.5f) ? 1f : 0f;
            _anim.Start();
            if (Toggled != null) Toggled(this, EventArgs.Empty);
        }
        protected override void Dispose(bool disposing)
        {
            if (disposing && _anim != null) _anim.Dispose();
            base.Dispose(disposing);
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            var rect = new Rectangle(0, 0, Width - 1, Height - 1);
            using (var path = Ui.RoundRect(rect, 8))
            {
                using (var bg = new SolidBrush(Ui.Input))
                    g.FillPath(bg, path);
                using (var pen = new Pen(Ui.Line, 1f))
                    g.DrawPath(pen, path);
            }
            int pad = 2;
            int knobW = (Width - pad * 2) / 2;
            int knobX = pad + (int)(knobW * _pos);
            var knob = new Rectangle(knobX, pad, knobW, Height - pad * 2 - 1);
            using (var path = Ui.RoundRect(knob, 6))
            {
                using (var brush = new SolidBrush(Color.FromArgb(38, 44, 56)))
                    g.FillPath(brush, path);
                using (var pen = new Pen(Color.FromArgb(49, 56, 73), 1f))
                    g.DrawPath(pen, path);
            }
            using (var font = Ui.Body(8f, true))
            {
                Color left = _pos < 0.5f ? Ui.Text : Ui.Muted;
                Color right = _pos >= 0.5f ? Ui.Text : Ui.Muted;
                using (var b1 = new SolidBrush(left))
                using (var b2 = new SolidBrush(right))
                using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                {
                    g.DrawString("RU", font, b1, new RectangleF(pad, 0, knobW, Height), sf);
                    g.DrawString("EN", font, b2, new RectangleF(Width / 2f, 0, knobW, Height), sf);
                }
            }
        }
    }
    public class StrategySelector : Control
    {
        private static readonly Color Fill = Ui.Input;
        private static readonly Color Border = Ui.Line;
        private static readonly Color BorderHover = Color.FromArgb(58, 66, 84);
        private static readonly Color TextColor = Ui.Text;
        private static readonly Color Dim = Ui.Muted;
        private readonly List<string> _items = new List<string>();
        private int _selectedIndex = -1;
        private bool _hover;
        private Form _popup;
        private ListBox _list;
        public event EventHandler SelectionChanged;
        public StrategySelector()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            Height = 32;
            Cursor = Cursors.Hand;
        }
        public int SelectedIndex
        {
            get { return _selectedIndex; }
        }
        public string SelectedItem
        {
            get
            {
                if (_selectedIndex < 0 || _selectedIndex >= _items.Count) return null;
                return _items[_selectedIndex];
            }
        }
        public void SetItems(List<string> items, int selectedIndex)
        {
            ClosePopup();
            _items.Clear();
            if (items != null) _items.AddRange(items);
            if (selectedIndex < 0 || selectedIndex >= _items.Count) selectedIndex = -1;
            _selectedIndex = selectedIndex;
            Invalidate();
        }
        protected override void OnMouseEnter(EventArgs e)
        {
            base.OnMouseEnter(e);
            _hover = true;
            Invalidate();
        }
        protected override void OnMouseLeave(EventArgs e)
        {
            base.OnMouseLeave(e);
            _hover = false;
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            var rect = new Rectangle(0, 0, Width - 1, Height - 1);
            using (var path = Ui.RoundRect(rect, 8))
            {
                using (var brush = new SolidBrush(Enabled ? Fill : Color.FromArgb(20, 24, 34)))
                    g.FillPath(brush, path);
                using (var pen = new Pen(Enabled ? (_hover ? BorderHover : Border) : Ui.LineSoft, 1f))
                    g.DrawPath(pen, path);
            }
            string text = SelectedItem ?? (_items.Count == 0 ? Loc.S("Стратегии не найдены", "No strategies found") : Loc.S("Выберите стратегию", "Select strategy"));
            using (var font = Ui.Body(9.5f, false))
            using (var brush = new SolidBrush(Enabled ? TextColor : Dim))
            using (var format = new StringFormat())
            {
                format.LineAlignment = StringAlignment.Center;
                format.Trimming = StringTrimming.EllipsisCharacter;
                format.FormatFlags = StringFormatFlags.NoWrap;
                g.DrawString(text, font, brush,
                    new RectangleF(12, 0, Width - 38, Height), format);
            }
            using (var pen = new Pen(Enabled ? Color.FromArgb(150, 158, 176) : Dim, 1.5f))
            {
                pen.StartCap = LineCap.Round;
                pen.EndCap = LineCap.Round;
                int cx = Width - 18;
                int cy = Height / 2;
                g.DrawLine(pen, cx - 4, cy - 2, cx, cy + 2);
                g.DrawLine(pen, cx, cy + 2, cx + 4, cy - 2);
            }
        }
        protected override void OnClick(EventArgs e)
        {
            base.OnClick(e);
            if (!Enabled || _items.Count == 0) return;
            ShowMenu();
        }
        private void ShowMenu()
        {
            if (_popup != null)
            {
                ClosePopup();
                return;
            }
            var screen = Screen.FromControl(this);
            var area = screen.WorkingArea;
            var host = FindForm();
            var popup = new Form();
            popup.FormBorderStyle = FormBorderStyle.None;
            popup.ShowInTaskbar = false;
            popup.StartPosition = FormStartPosition.Manual;
            popup.BackColor = Ui.Line;
            popup.Padding = new Padding(1);
            var list = new ListBox();
            list.BorderStyle = BorderStyle.None;
            list.BackColor = Ui.Card;
            list.ForeColor = TextColor;
            list.Font = Ui.Body(9.5f, false);
            list.DrawMode = DrawMode.OwnerDrawFixed;
            list.ItemHeight = 30;
            list.IntegralHeight = false;
            list.Dock = DockStyle.Fill;
            foreach (var item in _items) list.Items.Add(item);
            if (_selectedIndex >= 0)
            {
                list.SelectedIndex = _selectedIndex;
                list.TopIndex = _selectedIndex;
            }
            list.DrawItem += delegate(object s, DrawItemEventArgs e)
            {
                if (e.Index < 0) return;
                bool selected = (e.State & DrawItemState.Selected) == DrawItemState.Selected;
                using (var brush = new SolidBrush(selected ? Color.FromArgb(30, 36, 48) : Ui.Card))
                    e.Graphics.FillRectangle(brush, e.Bounds);
                if (e.Index == _selectedIndex)
                {
                    using (var brush = new SolidBrush(Ui.Green))
                        e.Graphics.FillEllipse(brush, e.Bounds.X + 10, e.Bounds.Y + e.Bounds.Height / 2 - 2, 4, 4);
                }
                using (var brush = new SolidBrush(e.Index == _selectedIndex ? TextColor : Ui.TextDim))
                using (var format = new StringFormat())
                {
                    format.LineAlignment = StringAlignment.Center;
                    format.Trimming = StringTrimming.EllipsisCharacter;
                    format.FormatFlags = StringFormatFlags.NoWrap;
                    e.Graphics.DrawString(list.Items[e.Index].ToString(), list.Font, brush,
                        new RectangleF(e.Bounds.X + 22, e.Bounds.Y, e.Bounds.Width - 28, e.Bounds.Height), format);
                }
            };
            list.Click += delegate
            {
                if (list.SelectedIndex >= 0) Commit(list.SelectedIndex);
                else ClosePopup();
            };
            list.KeyDown += delegate(object s, KeyEventArgs e)
            {
                if (e.KeyCode == Keys.Enter)
                {
                    e.Handled = true;
                    if (list.SelectedIndex >= 0) Commit(list.SelectedIndex);
                    else ClosePopup();
                }
                else if (e.KeyCode == Keys.Escape)
                {
                    e.Handled = true;
                    ClosePopup();
                }
            };
            popup.Deactivate += delegate { ClosePopup(); };
            popup.Controls.Add(list);
            int desired = _items.Count * 30 + 2;
            int maxHeight = Math.Max(120, area.Height - 40);
            if (desired > maxHeight) desired = maxHeight;
            var below = PointToScreen(new Point(0, Height + 2));
            int y = below.Y;
            if (y + desired > area.Bottom)
            {
                int aboveY = PointToScreen(new Point(0, 0)).Y - desired - 2;
                y = Math.Max(area.Top, aboveY);
            }
            popup.SetBounds(below.X, y, Math.Max(Width, 380), desired);
            _popup = popup;
            _list = list;
            popup.Show(host);
            list.Focus();
        }
        private void Commit(int index)
        {
            ClosePopup();
            if (index < 0 || index >= _items.Count || index == _selectedIndex) return;
            _selectedIndex = index;
            Invalidate();
            var handler = SelectionChanged;
            if (handler != null) handler(this, EventArgs.Empty);
        }
        private void ClosePopup()
        {
            var popup = _popup;
            _popup = null;
            _list = null;
            if (popup != null)
            {
                try { popup.Close(); } catch { }
                try { popup.Dispose(); } catch { }
            }
        }
    }
    public class SelectBox : Control
    {
        private readonly List<string> _items = new List<string>();
        private int _selectedIndex = -1;
        private bool _hover;
        private Form _popup;
        private ListBox _list;
        public event EventHandler SelectedIndexChanged;
        public SelectBox()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            Size = new Size(140, 32);
            Cursor = Cursors.Hand;
        }
        public List<string> Items { get { return _items; } }
        public int SelectedIndex
        {
            get { return _selectedIndex; }
            set
            {
                if (value < -1 || value >= _items.Count) value = -1;
                if (_selectedIndex == value) return;
                _selectedIndex = value;
                Invalidate();
                var handler = SelectedIndexChanged;
                if (handler != null) handler(this, EventArgs.Empty);
            }
        }
        public string SelectedItem
        {
            get
            {
                if (_selectedIndex < 0 || _selectedIndex >= _items.Count) return null;
                return _items[_selectedIndex];
            }
            set
            {
                int index = value == null ? -1 : _items.IndexOf(value);
                SelectedIndex = index;
            }
        }
        protected override void OnMouseEnter(EventArgs e)
        {
            base.OnMouseEnter(e);
            _hover = true;
            Invalidate();
        }
        protected override void OnMouseLeave(EventArgs e)
        {
            base.OnMouseLeave(e);
            _hover = false;
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            var rect = new Rectangle(0, 0, Width - 1, Height - 1);
            using (var path = Ui.RoundRect(rect, 8))
            {
                using (var brush = new SolidBrush(Enabled ? Ui.Input : Color.FromArgb(20, 24, 34)))
                    g.FillPath(brush, path);
                using (var pen = new Pen(Enabled ? (_hover ? Color.FromArgb(58, 66, 84) : Ui.Line) : Ui.LineSoft, 1f))
                    g.DrawPath(pen, path);
            }
            string text = SelectedItem ?? "";
            using (var font = Ui.Body(9.5f, false))
            using (var brush = new SolidBrush(Enabled ? Ui.Text : Ui.Muted))
            using (var format = new StringFormat())
            {
                format.LineAlignment = StringAlignment.Center;
                format.Trimming = StringTrimming.EllipsisCharacter;
                format.FormatFlags = StringFormatFlags.NoWrap;
                g.DrawString(text, font, brush, new RectangleF(10, 0, Width - 32, Height), format);
            }
            using (var pen = new Pen(Enabled ? Color.FromArgb(150, 158, 176) : Ui.Muted, 1.5f))
            {
                pen.StartCap = LineCap.Round;
                pen.EndCap = LineCap.Round;
                int cx = Width - 16;
                int cy = Height / 2;
                g.DrawLine(pen, cx - 3, cy - 2, cx, cy + 2);
                g.DrawLine(pen, cx, cy + 2, cx + 3, cy - 2);
            }
        }
        protected override void OnClick(EventArgs e)
        {
            base.OnClick(e);
            if (!Enabled || _items.Count == 0) return;
            ShowMenu();
        }
        private void ShowMenu()
        {
            if (_popup != null)
            {
                ClosePopup();
                return;
            }
            var screen = Screen.FromControl(this);
            var area = screen.WorkingArea;
            var host = FindForm();
            var popup = new Form();
            popup.FormBorderStyle = FormBorderStyle.None;
            popup.ShowInTaskbar = false;
            popup.StartPosition = FormStartPosition.Manual;
            popup.BackColor = Ui.Line;
            popup.Padding = new Padding(1);
            var list = new ListBox();
            list.BorderStyle = BorderStyle.None;
            list.BackColor = Ui.Card;
            list.ForeColor = Ui.Text;
            list.Font = Ui.Body(9.5f, false);
            list.DrawMode = DrawMode.OwnerDrawFixed;
            list.ItemHeight = 30;
            list.IntegralHeight = false;
            list.Dock = DockStyle.Fill;
            foreach (var item in _items) list.Items.Add(item);
            if (_selectedIndex >= 0)
            {
                list.SelectedIndex = _selectedIndex;
                list.TopIndex = _selectedIndex;
            }
            list.DrawItem += delegate(object s, DrawItemEventArgs e)
            {
                if (e.Index < 0) return;
                bool selected = (e.State & DrawItemState.Selected) == DrawItemState.Selected;
                using (var brush = new SolidBrush(selected ? Color.FromArgb(30, 36, 48) : Ui.Card))
                    e.Graphics.FillRectangle(brush, e.Bounds);
                if (e.Index == _selectedIndex)
                {
                    using (var brush = new SolidBrush(Ui.Green))
                        e.Graphics.FillEllipse(brush, e.Bounds.X + 10, e.Bounds.Y + e.Bounds.Height / 2 - 2, 4, 4);
                }
                using (var brush = new SolidBrush(e.Index == _selectedIndex ? Ui.Text : Ui.TextDim))
                using (var format = new StringFormat())
                {
                    format.LineAlignment = StringAlignment.Center;
                    format.Trimming = StringTrimming.EllipsisCharacter;
                    format.FormatFlags = StringFormatFlags.NoWrap;
                    e.Graphics.DrawString(list.Items[e.Index].ToString(), list.Font, brush,
                        new RectangleF(e.Bounds.X + 22, e.Bounds.Y, e.Bounds.Width - 28, e.Bounds.Height), format);
                }
            };
            list.Click += delegate
            {
                if (list.SelectedIndex >= 0) Commit(list.SelectedIndex);
                else ClosePopup();
            };
            list.KeyDown += delegate(object s, KeyEventArgs e)
            {
                if (e.KeyCode == Keys.Enter)
                {
                    e.Handled = true;
                    if (list.SelectedIndex >= 0) Commit(list.SelectedIndex);
                    else ClosePopup();
                }
                else if (e.KeyCode == Keys.Escape)
                {
                    e.Handled = true;
                    ClosePopup();
                }
            };
            popup.Deactivate += delegate { ClosePopup(); };
            popup.Controls.Add(list);
            int desired = _items.Count * 30 + 2;
            int maxHeight = Math.Max(120, area.Height - 40);
            if (desired > maxHeight) desired = maxHeight;
            var below = PointToScreen(new Point(0, Height + 2));
            int y = below.Y;
            if (y + desired > area.Bottom)
            {
                int aboveY = PointToScreen(new Point(0, 0)).Y - desired - 2;
                y = Math.Max(area.Top, aboveY);
            }
            popup.SetBounds(below.X, y, Math.Max(Width, 170), desired);
            _popup = popup;
            _list = list;
            popup.Show(host);
            list.Focus();
        }
        private void Commit(int index)
        {
            ClosePopup();
            if (index < 0 || index >= _items.Count || index == _selectedIndex) return;
            _selectedIndex = index;
            Invalidate();
            var handler = SelectedIndexChanged;
            if (handler != null) handler(this, EventArgs.Empty);
        }
        private void ClosePopup()
        {
            var popup = _popup;
            _popup = null;
            _list = null;
            if (popup != null)
            {
                try { popup.Close(); } catch { }
                try { popup.Dispose(); } catch { }
            }
        }
    }
}
