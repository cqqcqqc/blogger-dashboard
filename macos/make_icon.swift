import Cocoa

// 尺寸
let s: CGFloat = 1024
let rect = NSRect(x: 0, y: 0, width: s, height: s)

// 离图
let colorSpace = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data: nil, width: Int(s), height: Int(s), bitsPerComponent: 8, bytesPerRow: 0, space: colorSpace, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!

// 1) 圆角方形背景（渐变：玫红 #FF2E63 -> 紫 #7C3AED）
let radius: CGFloat = s * 0.22
let bgPath = NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
ctx.saveGState()
bgPath.addClip()

let gradient = CGGradient(colorsSpace: colorSpace, colors: [
    NSColor(red: 1.0, green: 0.18, blue: 0.39, alpha: 1).cgColor,
    NSColor(red: 0.49, green: 0.23, blue: 0.93, alpha: 1).cgColor
] as CFArray, locations: [0.0, 1.0])!
ctx.drawLinearGradient(gradient, start: CGPoint(x: 0, y: s), end: CGPoint(x: s, y: 0), options: [])
ctx.restoreGState()

// 2) 中央白色“上升曲线 + 光点”图形（象征多平台增长）
ctx.saveGState()
ctx.setStrokeColor(NSColor.white.cgColor)
ctx.setFillColor(NSColor.white.cgColor)
ctx.setLineWidth(s * 0.055)
ctx.setLineCap(.round)
ctx.setLineJoin(.round)

// 上升折线（从左下到右上）
let pad = s * 0.24
let yBase = s * 0.30
let yTop  = s * 0.72
ctx.move(to: CGPoint(x: pad, y: yBase))
ctx.addLine(to: CGPoint(x: s*0.38, y: s*0.46))
ctx.addLine(to: CGPoint(x: s*0.60, y: s*0.40))
ctx.addLine(to: CGPoint(x: s - pad, y: yTop))
ctx.strokePath()

// 顶端箭头
let tipX = s - pad, tipY = yTop
ctx.move(to: CGPoint(x: tipX, y: tipY - s*0.10))
ctx.addLine(to: CGPoint(x: tipX, y: tipY))
ctx.addLine(to: CGPoint(x: tipX - s*0.10, y: tipY))
ctx.strokePath()

// 三个节点光点
let dots: [CGPoint] = [
    CGPoint(x: pad, y: yBase),
    CGPoint(x: s*0.50, y: s*0.43),
    CGPoint(x: s - pad, y: yTop)
]
for d in dots {
    let dr = s * 0.05
    ctx.fillEllipse(in: CGRect(x: d.x - dr, y: d.y - dr, width: dr*2, height: dr*2))
}
ctx.restoreGState()

// 3) 输出 PNG
let cgImage = ctx.makeImage()!
let rep = NSBitmapImageRep(cgImage: cgImage)
let pngData = rep.representation(using: .png, properties: [:])!
let outPath = CommandLine.arguments[1]
try pngData.write(to: URL(fileURLWithPath: outPath))
print("ICON_OK: \(outPath)")
