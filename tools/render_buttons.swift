import AppKit
import Foundation

func render(_ text: String, _ w: Int, _ h: Int,
            _ r: CGFloat, _ g: CGFloat, _ b: CGFloat,
            _ path: String) {
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h,
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                                     isPlanar: false, colorSpaceName: .deviceRGB,
                                     bytesPerRow: 0, bitsPerPixel: 0) else { exit(1) }
    rep.size = NSSize(width: w, height: h)

    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

    NSColor.clear.setFill()
    NSBezierPath(rect: NSRect(x: 0, y: 0, width: w, height: h)).fill()

    let inset: CGFloat = 3
    let rect = NSRect(x: inset, y: inset,
                      width: CGFloat(w) - 2 * inset,
                      height: CGFloat(h) - 2 * inset)
    let p = NSBezierPath(roundedRect: rect, xRadius: rect.height / 2, yRadius: rect.height / 2)
    NSColor(calibratedRed: r, green: g, blue: b, alpha: 1).setFill()
    p.fill()
    NSColor.white.withAlphaComponent(0.9).setStroke()
    p.lineWidth = 4
    p.stroke()

    let font = NSFont.systemFont(ofSize: CGFloat(h) * 0.40, weight: .bold)
    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: NSColor.white
    ]
    let s = NSAttributedString(string: text, attributes: attrs)
    let size = s.size()
    s.draw(at: NSPoint(x: (CGFloat(w) - size.width) / 2,
                       y: (CGFloat(h) - size.height) / 2))

    NSGraphicsContext.restoreGraphicsState()

    guard let data = rep.representation(using: .png, properties: [:]) else { exit(1) }
    try? data.write(to: URL(fileURLWithPath: path))
}

let out = CommandLine.arguments[1]
render("开始长征", 240, 88, 0.84, 0.16, 0.16, out + "/btn_start.png")
render("下一站", 240, 88, 0.20, 0.45, 0.55, out + "/btn_next.png")
render("A", 160, 112, 0.18, 0.42, 0.62, out + "/btn_a.png")
render("B", 160, 112, 0.18, 0.54, 0.34, out + "/btn_b.png")
render("C", 160, 112, 0.85, 0.47, 0.09, out + "/btn_c.png")
