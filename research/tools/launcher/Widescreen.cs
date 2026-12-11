// The HUD for wide screens: the patch in soa.exe that gives the game a design
// space of the screen's own aspect instead of the 800 by 600 it stretches
// onto everything, and the mission layout re-laid out for it.
//
// The reading behind it is in tools/widescreen_hud.py; this file only has to
// know the outcome. The script writes WidescreenData.cs: the sites the patch
// touches (the same set for every variant), their bytes as shipped, and for
// each aspect of screen and each HUD size the bytes and the layout. The
// launcher picks the variant by the resolution chosen and the size wanted,
// writes its bytes on Play, and reads back which one is in from the two
// mapping floats. The layout goes beside the game as a loose file, which
// wins over the archive; turning the HUD off removes it again.

using System;
using System.Collections.Generic;
using System.IO;

internal sealed class HudVariant
{
    public readonly string Aspect;
    public readonly int Width, Height;
    /// The bytes of every site, concatenated, as hex.
    public readonly string Bytes;
    /// LAY_MISSION_MAIN.lay for this space, base64.
    public readonly string Layout;

    public HudVariant(string aspect, int width, int height, string bytes, string layout)
    {
        Aspect = aspect; Width = width; Height = height; Bytes = bytes; Layout = layout;
    }

    public double Ratio { get { return (double)Width / Height; } }
}

internal static class Widescreen
{
    /// The HUD sizes offered, as the height of the design space: 600 is the
    /// size the game shipped with, the others make the HUD smaller.
    public static readonly int[] Heights = { 600, 720, 900, 1080 };
    public static readonly string[] Names = { "large, as shipped", "medium", "small", "tiny" };

    public const string LayoutFile = @"Data\GUIData\Layouts\LAY_MISSION_MAIN.lay";
    private const int InvWidthOffset = 0x3D059C, InvHeightOffset = 0x3D0598;

    /// The design space the exe holds: 800 by 600 as shipped.
    public static void DesignOf(byte[] data, out int width, out int height)
    {
        width = (int)Math.Round(1 / BitConverter.ToSingle(data, InvWidthOffset));
        height = (int)Math.Round(1 / BitConverter.ToSingle(data, InvHeightOffset));
    }

    /// The variant for a screen of this size and a HUD of this height, or
    /// null when the stock space is the one (a 4:3 screen with the large HUD).
    public static HudVariant Choose(int screenWidth, int screenHeight, int height)
    {
        double ratio = (double)screenWidth / screenHeight;
        HudVariant best = null;
        foreach (HudVariant v in WidescreenData.Variants)
            if (v.Height == height && (best == null || Math.Abs(v.Ratio - ratio) < Math.Abs(best.Ratio - ratio)))
                best = v;
        // A 4:3 screen at the large size is the game as shipped, which the
        // table does not carry; the nearest variant would be a wrong one.
        if (best != null && Math.Abs(best.Ratio - ratio) > 0.08 && height == Heights[0]) return null;
        return best;
    }

    /// Play.exe -hud off|large|medium|small|tiny [WxH]. True when written.
    public static bool Command(string[] args, int at)
    {
        string choice = at < args.Length ? args[at].ToLowerInvariant() : "";
        int index = Array.IndexOf(new[] { "off", "large", "medium", "small", "tiny" }, choice);
        if (index < 0)
        {
            Console.Error.WriteLine("Play.exe -hud off|large|medium|small|tiny [WxH]");
            return false;
        }
        int w = 0, h = 0;
        string[] size = at + 1 < args.Length ? args[at + 1].ToLowerInvariant().Split('x') : new string[0];
        if (size.Length == 2) { int.TryParse(size[0], out w); int.TryParse(size[1], out h); }
        if ((w == 0 || h == 0) && !LauncherWindow.GetDesktopResolution(out w, out h))
        {
            Console.Error.WriteLine("the size of the screen is not known; give it as WxH");
            return false;
        }
        HudVariant variant = index == 0 ? null : Choose(w, h, Heights[index - 1]);
        string problem = Apply(GamePath.Exe, GamePath.In(), variant);
        if (problem != null)
        {
            Console.Error.WriteLine(problem);
            return false;
        }
        Console.WriteLine(variant == null ? "the HUD is stretched to the screen, as shipped"
                          : "the HUD is unstretched, " + Names[index - 1] + ": a " + variant.Width + " by "
                            + variant.Height + " space for a " + variant.Aspect + " screen");
        return true;
    }

    private static byte[] Hex(string hex)
    {
        var b = new byte[hex.Length / 2];
        for (int i = 0; i < b.Length; i++)
            b[i] = Convert.ToByte(hex.Substring(2 * i, 2), 16);
        return b;
    }

    private static bool SiteMatches(byte[] data, int site, int start, byte[] bytes)
    {
        for (int i = 0; i < WidescreenData.Lengths[site]; i++)
            if (data[WidescreenData.Offsets[site] + i] != bytes[start + i]) return false;
        return true;
    }

    /// Writes the variant into soa.exe and its layout beside the game, or the
    /// bytes as shipped and no layout for null. Null when done, otherwise
    /// why not - an exe whose sites hold something this table does not know
    /// is left alone rather than damaged.
    public static string Apply(string exePath, string gameDir, HudVariant variant)
    {
        byte[] data = File.ReadAllBytes(exePath);
        byte[] stock = Hex(WidescreenData.Stock);
        var known = new List<byte[]> { stock };
        foreach (HudVariant v in WidescreenData.Variants) known.Add(Hex(v.Bytes));
        byte[] wanted = variant == null ? stock : Hex(variant.Bytes);

        int total = 0;
        foreach (int n in WidescreenData.Lengths) total += n;
        if (wanted.Length != total || WidescreenData.Offsets[WidescreenData.Offsets.Length - 1] >= data.Length)
            return "the table and the exe do not match";

        int start = 0;
        for (int site = 0; site < WidescreenData.Offsets.Length; site++)
        {
            bool recognised = false;
            foreach (byte[] k in known)
                if (SiteMatches(data, site, start, k)) { recognised = true; break; }
            if (!recognised)
                return "soa.exe holds unknown bytes at 0x" + WidescreenData.Offsets[site].ToString("X");
            start += WidescreenData.Lengths[site];
        }

        start = 0;
        for (int site = 0; site < WidescreenData.Offsets.Length; site++)
        {
            Array.Copy(wanted, start, data, WidescreenData.Offsets[site], WidescreenData.Lengths[site]);
            start += WidescreenData.Lengths[site];
        }
        File.WriteAllBytes(exePath, data);

        string layout = Path.Combine(gameDir, LayoutFile);
        if (variant == null)
        {
            if (File.Exists(layout)) File.Delete(layout);
        }
        else
        {
            Directory.CreateDirectory(Path.GetDirectoryName(layout));
            File.WriteAllBytes(layout, Convert.FromBase64String(variant.Layout));
        }
        return null;
    }
}
