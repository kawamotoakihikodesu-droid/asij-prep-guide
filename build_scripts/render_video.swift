import Foundation
import AppKit
import CoreGraphics
import CoreText
import AVFoundation

// MARK: - Models
struct Segment: Codable {
    let start: Double
    let end: Double
    let caption: String
}

struct Slide: Codable {
    let id: Int
    let chapter: String
    let title: String
    let subtitle: String
    let character: String
    let theme: String
    let layout: String
    let bullets: [String]
    let badge: String
    let start: Double
    let end: Double
    let segments: [Segment]
}

struct TimingMeta: Codable {
    let total_duration: Double
    let slides: [Slide]
}

struct ThemePalette {
    let bgTop: NSColor
    let bgBottom: NSColor
    let accent: NSColor
    let accentSoft: NSColor
    let cardBorder: NSColor
}

func palette(for name: String) -> ThemePalette {
    switch name {
    case "coral":
        return ThemePalette(
            bgTop: NSColor(red: 1.00, green: 0.95, blue: 0.96, alpha: 1.0),
            bgBottom: NSColor(red: 0.99, green: 0.90, blue: 0.93, alpha: 1.0),
            accent: NSColor(red: 0.91, green: 0.42, blue: 0.54, alpha: 1.0),
            accentSoft: NSColor(red: 0.99, green: 0.86, blue: 0.90, alpha: 1.0),
            cardBorder: NSColor(red: 0.95, green: 0.72, blue: 0.79, alpha: 1.0)
        )
    case "mint":
        return ThemePalette(
            bgTop: NSColor(red: 0.93, green: 0.99, blue: 0.97, alpha: 1.0),
            bgBottom: NSColor(red: 0.88, green: 0.96, blue: 0.94, alpha: 1.0),
            accent: NSColor(red: 0.22, green: 0.67, blue: 0.58, alpha: 1.0),
            accentSoft: NSColor(red: 0.84, green: 0.96, blue: 0.93, alpha: 1.0),
            cardBorder: NSColor(red: 0.62, green: 0.86, blue: 0.80, alpha: 1.0)
        )
    case "sky":
        return ThemePalette(
            bgTop: NSColor(red: 0.93, green: 0.97, blue: 1.00, alpha: 1.0),
            bgBottom: NSColor(red: 0.88, green: 0.94, blue: 0.99, alpha: 1.0),
            accent: NSColor(red: 0.28, green: 0.55, blue: 0.87, alpha: 1.0),
            accentSoft: NSColor(red: 0.85, green: 0.93, blue: 1.00, alpha: 1.0),
            cardBorder: NSColor(red: 0.67, green: 0.82, blue: 0.96, alpha: 1.0)
        )
    default: // lavender
        return ThemePalette(
            bgTop: NSColor(red: 0.96, green: 0.94, blue: 1.00, alpha: 1.0),
            bgBottom: NSColor(red: 0.92, green: 0.89, blue: 0.99, alpha: 1.0),
            accent: NSColor(red: 0.53, green: 0.39, blue: 0.85, alpha: 1.0),
            accentSoft: NSColor(red: 0.91, green: 0.87, blue: 0.99, alpha: 1.0),
            cardBorder: NSColor(red: 0.77, green: 0.70, blue: 0.94, alpha: 1.0)
        )
    }
}

let textDark = NSColor(red: 0.19, green: 0.17, blue: 0.27, alpha: 1.0)
let textMuted = NSColor(red: 0.40, green: 0.37, blue: 0.50, alpha: 1.0)

func jpFont(_ size: CGFloat, bold: Bool = false) -> NSFont {
    if bold {
        if let f = NSFont(name: "HiraginoSans-W6", size: size) { return f }
        if let f = NSFont(name: "HiraMaruProN-W4", size: size) { return f }
    } else {
        if let f = NSFont(name: "HiraMaruProN-W4", size: size) { return f }
        if let f = NSFont(name: "HiraginoSans-W3", size: size) { return f }
    }
    return NSFont.systemFont(ofSize: size, weight: bold ? .bold : .regular)
}

func drawRoundedRect(_ rect: NSRect, radius: CGFloat, fill: NSColor?, stroke: NSColor? = nil, lineWidth: CGFloat = 2.0) {
    let path = NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius)
    if let fill = fill {
        fill.setFill()
        path.fill()
    }
    if let stroke = stroke {
        stroke.setStroke()
        path.lineWidth = lineWidth
        path.stroke()
    }
}

func drawText(_ text: String, in rect: NSRect, font: NSFont, color: NSColor, align: NSTextAlignment = .left, lineSpacing: CGFloat = 4.0) {
    let para = NSMutableParagraphStyle()
    para.alignment = align
    para.lineSpacing = lineSpacing
    para.lineBreakMode = .byWordWrapping
    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: color,
        .paragraphStyle: para
    ]
    let nsStr = text as NSString
    nsStr.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading], attributes: attrs)
}

func renderFrame(
    cgCtx: CGContext,
    width: Int,
    height: Int,
    slide: Slide,
    t: Double,
    totalDuration: Double,
    images: [String: NSImage]
) {
    let W = CGFloat(width)
    let H = CGFloat(height)
    let pal = palette(for: slide.theme)

    // Use top-left coordinate system for intuitive layout via NSGraphicsContext(cgContext:flipped:true)
    cgCtx.saveGState()
    cgCtx.translateBy(x: 0, y: H)
    cgCtx.scaleBy(x: 1, y: -1)
    let nsCtx = NSGraphicsContext(cgContext: cgCtx, flipped: true)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = nsCtx

    // 1. Background pastel gradient
    let grad = NSGradient(starting: pal.bgTop, ending: pal.bgBottom)
    grad?.draw(in: NSRect(x: 0, y: 0, width: W, height: H), angle: 90)

    // 2. Subtle floating pastel bokeh circles
    let dots: [(CGFloat, CGFloat, CGFloat, CGFloat)] = [
        (110, 120, 70, 0.7),
        (1170, 110, 90, 0.5),
        (820, 620, 65, 0.9),
        (260, 590, 55, 0.6),
        (600, 90, 45, 0.8),
        (1060, 540, 80, 0.4)
    ]
    for (idx, d) in dots.enumerated() {
        let dy = CGFloat(sin(t * Double(d.3) + Double(idx)) * 10.0)
        let dx = CGFloat(cos(t * Double(d.3) * 0.7 + Double(idx)) * 8.0)
        let r = NSRect(x: d.0 - d.2 + dx, y: d.1 - d.2 + dy, width: d.2 * 2, height: d.2 * 2)
        pal.accentSoft.withAlphaComponent(0.55).setFill()
        NSBezierPath(ovalIn: r).fill()
    }

    // 3. Top progress bar
    let prog = CGFloat(min(1.0, max(0.0, t / totalDuration)))
    NSColor.white.withAlphaComponent(0.6).setFill()
    NSBezierPath(rect: NSRect(x: 0, y: 0, width: W, height: 6)).fill()
    pal.accent.setFill()
    NSBezierPath(rect: NSRect(x: 0, y: 0, width: W * prog, height: 6)).fill()

    // Slide entrance alpha & subtle slide-up
    let localT = max(0.0, t - slide.start)
    let enterProgress = min(1.0, localT / 0.45)
    let easeOut = 1.0 - pow(1.0 - enterProgress, 3.0)
    let slideOffsetY = CGFloat((1.0 - easeOut) * 14.0)

    // 4. Header row: Chapter pill + Accent badge
    let chapRect = NSRect(x: 44, y: 26, width: 280, height: 34)
    drawRoundedRect(chapRect, radius: 17, fill: pal.accent, stroke: nil)
    drawText(slide.chapter, in: NSRect(x: 44, y: 33, width: 280, height: 24), font: jpFont(15, bold: true), color: .white, align: .center)

    let badgeRect = NSRect(x: W - 310, y: 26, width: 266, height: 34)
    drawRoundedRect(badgeRect, radius: 17, fill: .white, stroke: pal.accent, lineWidth: 2)
    drawText(slide.badge, in: NSRect(x: W - 304, y: 33, width: 254, height: 24), font: jpFont(14, bold: true), color: pal.accent, align: .center)

    // 5. Title & Subtitle (left content area width = 820)
    let contentX: CGFloat = 44
    let contentW: CGFloat = 835
    drawText(slide.title, in: NSRect(x: contentX, y: 74 + slideOffsetY, width: contentW, height: 48), font: jpFont(31, bold: true), color: textDark)
    drawText(slide.subtitle, in: NSRect(x: contentX, y: 122 + slideOffsetY, width: contentW, height: 32), font: jpFont(17, bold: false), color: textMuted)

    // Divider line
    pal.cardBorder.setFill()
    NSBezierPath(roundedRect: NSRect(x: contentX, y: 156 + slideOffsetY, width: 120, height: 4), xRadius: 2, yRadius: 2).fill()

    // 6. Right-side Character Card (Mirai-chan)
    let charCardX: CGFloat = 905
    let charCardY: CGFloat = 82
    let charCardW: CGFloat = 330
    let charCardH: CGFloat = 490
    let floatY = CGFloat(sin(t * 2.2) * 5.0)

    // Soft shadow
    drawRoundedRect(NSRect(x: charCardX + 4, y: charCardY + 6 + floatY, width: charCardW, height: charCardH), radius: 28, fill: pal.accent.withAlphaComponent(0.12))
    drawRoundedRect(NSRect(x: charCardX, y: charCardY + floatY, width: charCardW, height: charCardH), radius: 28, fill: .white, stroke: pal.cardBorder, lineWidth: 3)

    if let img = images[slide.character] {
        // Draw character fitted nicely inside the card
        let pad: CGFloat = 14
        let availW = charCardW - pad * 2
        let availH = charCardH - 64
        let imgSize = img.size
        let scale = min(availW / imgSize.width, availH / imgSize.height)
        let drawW = imgSize.width * scale
        let drawH = imgSize.height * scale
        let imgX = charCardX + (charCardW - drawW) / 2
        let imgY = charCardY + floatY + 12 + (availH - drawH) / 2
        img.draw(in: NSRect(x: imgX, y: imgY, width: drawW, height: drawH))
    }

    // Character name tag at bottom of card
    let tagRect = NSRect(x: charCardX + 35, y: charCardY + charCardH - 46 + floatY, width: charCardW - 70, height: 32)
    drawRoundedRect(tagRect, radius: 16, fill: pal.accentSoft, stroke: pal.cardBorder, lineWidth: 1.5)
    drawText("ガイド：ミライちゃん ✨", in: NSRect(x: tagRect.minX, y: tagRect.minY + 6, width: tagRect.width, height: 22), font: jpFont(15, bold: true), color: pal.accent, align: .center)

    // 7. Main Slide Content Area (y: 174 to 580)
    let areaY: CGFloat = 174 + slideOffsetY
    let areaH: CGFloat = 402

    if slide.layout == "hero" {
        let count = slide.bullets.count
        let cardH: CGFloat = (areaH - CGFloat(count - 1) * 18) / CGFloat(max(1, count))
        for (i, b) in slide.bullets.enumerated() {
            let cy = areaY + CGFloat(i) * (cardH + 18)
            drawRoundedRect(NSRect(x: contentX, y: cy, width: contentW, height: cardH), radius: 20, fill: .white, stroke: pal.cardBorder, lineWidth: 2.5)
            // Numbered pastel circle
            let circleRect = NSRect(x: contentX + 20, y: cy + (cardH - 46) / 2, width: 46, height: 46)
            pal.accent.setFill()
            NSBezierPath(ovalIn: circleRect).fill()
            drawText("\(i + 1)", in: NSRect(x: circleRect.minX, y: circleRect.minY + 10, width: 46, height: 30), font: jpFont(22, bold: true), color: .white, align: .center)
            drawText(b, in: NSRect(x: contentX + 82, y: cy + 20, width: contentW - 102, height: cardH - 30), font: jpFont(20, bold: true), color: textDark, lineSpacing: 6)
        }
    } else if slide.layout == "two_col" {
        let colW: CGFloat = (contentW - 20) / 2
        for (i, b) in slide.bullets.prefix(2).enumerated() {
            let parts = b.components(separatedBy: "|")
            let head = parts.first ?? ""
            let body = parts.count > 1 ? parts[1] : ""
            let cx = contentX + CGFloat(i) * (colW + 20)
            drawRoundedRect(NSRect(x: cx, y: areaY, width: colW, height: areaH), radius: 22, fill: .white, stroke: pal.cardBorder, lineWidth: 2.5)
            let headBg = i == 0 ? pal.accent : NSColor(red: 0.91, green: 0.42, blue: 0.54, alpha: 1.0)
            drawRoundedRect(NSRect(x: cx + 14, y: areaY + 14, width: colW - 28, height: 42), radius: 14, fill: headBg)
            drawText(head, in: NSRect(x: cx + 18, y: areaY + 24, width: colW - 36, height: 28), font: jpFont(16, bold: true), color: .white, align: .center)
            drawText(body, in: NSRect(x: cx + 20, y: areaY + 72, width: colW - 40, height: areaH - 86), font: jpFont(16, bold: false), color: textDark, lineSpacing: 9)
        }
    } else if slide.layout == "calendar" {
        // 2x2 cute calendar blocks with colored month headers & binder rings
        let colW: CGFloat = (contentW - 20) / 2
        let rowH: CGFloat = (areaH - 18) / 2
        let monthColors: [NSColor] = [
            NSColor(red: 0.53, green: 0.39, blue: 0.85, alpha: 1.0),
            NSColor(red: 0.91, green: 0.38, blue: 0.50, alpha: 1.0),
            NSColor(red: 0.22, green: 0.67, blue: 0.58, alpha: 1.0),
            NSColor(red: 0.28, green: 0.55, blue: 0.87, alpha: 1.0)
        ]
        for (i, b) in slide.bullets.prefix(4).enumerated() {
            let parts = b.components(separatedBy: "|")
            let monthTitle = parts.first ?? ""
            let body = parts.count > 1 ? parts[1] : ""
            let col = i % 2
            let row = i / 2
            let cx = contentX + CGFloat(col) * (colW + 20)
            let cy = areaY + CGFloat(row) * (rowH + 18)
            let mColor = monthColors[i % monthColors.count]

            drawRoundedRect(NSRect(x: cx, y: cy, width: colW, height: rowH), radius: 18, fill: .white, stroke: mColor.withAlphaComponent(0.5), lineWidth: 2.5)
            // Month top bar
            drawRoundedRect(NSRect(x: cx + 10, y: cy + 10, width: colW - 20, height: 38), radius: 12, fill: mColor)
            drawText("📅 " + monthTitle, in: NSRect(x: cx + 18, y: cy + 18, width: colW - 36, height: 26), font: jpFont(16, bold: true), color: .white)
            drawText(body, in: NSRect(x: cx + 18, y: cy + 56, width: colW - 36, height: rowH - 64), font: jpFont(15.5, bold: false), color: textDark, lineSpacing: 6)
        }
    } else if slide.layout == "pillars" {
        let count = slide.bullets.count
        let cardH: CGFloat = (areaH - CGFloat(count - 1) * 16) / CGFloat(max(1, count))
        let pillarColors: [NSColor] = [
            NSColor(red: 0.91, green: 0.42, blue: 0.54, alpha: 1.0),
            NSColor(red: 0.53, green: 0.39, blue: 0.85, alpha: 1.0),
            NSColor(red: 0.22, green: 0.67, blue: 0.58, alpha: 1.0)
        ]
        for (i, b) in slide.bullets.enumerated() {
            let parts = b.components(separatedBy: "|")
            let head = parts.first ?? ""
            let body = parts.count > 1 ? parts[1] : ""
            let cy = areaY + CGFloat(i) * (cardH + 16)
            let pColor = pillarColors[i % pillarColors.count]
            drawRoundedRect(NSRect(x: contentX, y: cy, width: contentW, height: cardH), radius: 20, fill: .white, stroke: pColor.withAlphaComponent(0.55), lineWidth: 2.5)
            // Left color bar
            drawRoundedRect(NSRect(x: contentX + 12, y: cy + 12, width: 10, height: cardH - 24), radius: 5, fill: pColor)
            drawText(head, in: NSRect(x: contentX + 34, y: cy + 14, width: contentW - 50, height: 28), font: jpFont(18, bold: true), color: pColor)
            drawText(body, in: NSRect(x: contentX + 34, y: cy + 46, width: contentW - 50, height: cardH - 54), font: jpFont(15.5, bold: false), color: textDark, lineSpacing: 5)
        }
    } else {
        // "cards" layout (3 or 4 cards stacked or 2x2)
        if slide.bullets.count == 4 {
            let colW: CGFloat = (contentW - 18) / 2
            let rowH: CGFloat = (areaH - 18) / 2
            for (i, b) in slide.bullets.enumerated() {
                let parts = b.components(separatedBy: "|")
                let head = parts.first ?? ""
                let body = parts.count > 1 ? parts[1] : ""
                let col = i % 2
                let row = i / 2
                let cx = contentX + CGFloat(col) * (colW + 18)
                let cy = areaY + CGFloat(row) * (rowH + 18)
                drawRoundedRect(NSRect(x: cx, y: cy, width: colW, height: rowH), radius: 18, fill: .white, stroke: pal.cardBorder, lineWidth: 2.5)
                drawRoundedRect(NSRect(x: cx + 12, y: cy + 12, width: colW - 24, height: 34), radius: 10, fill: pal.accentSoft)
                drawText(head, in: NSRect(x: cx + 20, y: cy + 19, width: colW - 40, height: 24), font: jpFont(15, bold: true), color: pal.accent)
                drawText(body, in: NSRect(x: cx + 18, y: cy + 56, width: colW - 36, height: rowH - 64), font: jpFont(15, bold: false), color: textDark, lineSpacing: 5.5)
            }
        } else {
            let count = slide.bullets.count
            let cardH: CGFloat = (areaH - CGFloat(count - 1) * 16) / CGFloat(max(1, count))
            for (i, b) in slide.bullets.enumerated() {
                let parts = b.components(separatedBy: "|")
                let head = parts.first ?? ""
                let body = parts.count > 1 ? parts[1] : ""
                let cy = areaY + CGFloat(i) * (cardH + 16)
                drawRoundedRect(NSRect(x: contentX, y: cy, width: contentW, height: cardH), radius: 18, fill: .white, stroke: pal.cardBorder, lineWidth: 2.5)
                drawText(head, in: NSRect(x: contentX + 22, y: cy + 16, width: contentW - 44, height: 28), font: jpFont(18, bold: true), color: pal.accent)
                drawText(body, in: NSRect(x: contentX + 22, y: cy + 48, width: contentW - 44, height: cardH - 56), font: jpFont(16, bold: false), color: textDark, lineSpacing: 5)
            }
        }
    }

    // 8. Bottom Subtitle / Caption Bar (synchronized with current spoken segment)
    var activeCaption = ""
    for seg in slide.segments {
        if t >= seg.start - 0.15 && t <= seg.end + 0.35 {
            activeCaption = seg.caption
            break
        }
    }
    if activeCaption.isEmpty, let last = slide.segments.last, t > last.end {
        activeCaption = last.caption
    } else if activeCaption.isEmpty, let first = slide.segments.first {
        activeCaption = first.caption
    }

    let capRect = NSRect(x: 44, y: H - 106, width: W - 88, height: 82)
    drawRoundedRect(capRect, radius: 20, fill: NSColor(red: 0.16, green: 0.13, blue: 0.25, alpha: 0.90), stroke: pal.accent.withAlphaComponent(0.7), lineWidth: 2)
    drawText(activeCaption, in: NSRect(x: 70, y: H - 91, width: W - 140, height: 60), font: jpFont(19, bold: true), color: .white, align: .center, lineSpacing: 5)

    NSGraphicsContext.restoreGraphicsState()
    cgCtx.restoreGState()
}

// MARK: - Main Rendering Pipeline
func main() throws {
    let baseDir = "/Users/akismac/.gemini/antigravity/scratch/asij-prep-guide"
    let metaURL = URL(fileURLWithPath: "\(baseDir)/build/slides_timing.json")
    let audioURL = URL(fileURLWithPath: "\(baseDir)/build/mixed_audio.m4a")
    let videoOnlyURL = URL(fileURLWithPath: "\(baseDir)/build/video_only.mp4")
    let finalVideoDir = URL(fileURLWithPath: "\(baseDir)/video")
    try FileManager.default.createDirectory(at: finalVideoDir, withIntermediateDirectories: true)
    let finalVideoURL = finalVideoDir.appendingPathComponent("asij_prep_guide.mp4")

    let data = try Data(contentsOf: metaURL)
    let meta = try JSONDecoder().decode(TimingMeta.self, from: data)

    // Preload character images
    var images: [String: NSImage] = [:]
    for s in meta.slides {
        if images[s.character] == nil {
            let p = "\(baseDir)/assets/\(s.character)"
            if let img = NSImage(contentsOfFile: p) {
                images[s.character] = img
            }
        }
    }

    let width = 1280
    let height = 720
    let fps: Int32 = 15
    let totalFrames = Int(ceil(meta.total_duration * Double(fps)))

    try? FileManager.default.removeItem(at: videoOnlyURL)
    try? FileManager.default.removeItem(at: finalVideoURL)

    let writer = try AVAssetWriter(outputURL: videoOnlyURL, fileType: .mp4)
    let videoSettings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: 185_000,
            AVVideoMaxKeyFrameIntervalKey: 150,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
        ]
    ]
    let writerInput = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings)
    writerInput.expectsMediaDataInRealTime = false

    let sourceAttrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: Int(kCVPixelFormatType_32BGRA),
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height,
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: writerInput, sourcePixelBufferAttributes: sourceAttrs)

    guard writer.canAdd(writerInput) else { fatalError("Cannot add video input") }
    writer.add(writerInput)
    if !writer.startWriting() {
        fatalError("startWriting failed: \(String(describing: writer.error))")
    }
    writer.startSession(atSourceTime: .zero)

    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let bitmapInfo = CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue

    print("Rendering \(totalFrames) frames (\(String(format: "%.1f", meta.total_duration))s @ \(fps)fps)...")
    var slideIdx = 0

    for frame in 0..<totalFrames {
        autoreleasepool {
            let t = Double(frame) / Double(fps)
            while slideIdx + 1 < meta.slides.count && t >= meta.slides[slideIdx + 1].start {
                slideIdx += 1
            }
            let slide = meta.slides[slideIdx]

            while !writerInput.isReadyForMoreMediaData {
                Thread.sleep(forTimeInterval: 0.002)
            }

            guard let pool = adaptor.pixelBufferPool else { fatalError("No pixelBufferPool") }
            var pbOut: CVPixelBuffer?
            CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pbOut)
            guard let pb = pbOut else { fatalError("Could not allocate pixel buffer") }

            CVPixelBufferLockBaseAddress(pb, [])
            if let baseAddr = CVPixelBufferGetBaseAddress(pb) {
                let bytesPerRow = CVPixelBufferGetBytesPerRow(pb)
                if let ctx = CGContext(
                    data: baseAddr,
                    width: width,
                    height: height,
                    bitsPerComponent: 8,
                    bytesPerRow: bytesPerRow,
                    space: colorSpace,
                    bitmapInfo: bitmapInfo
                ) {
                    renderFrame(
                        cgCtx: ctx,
                        width: width,
                        height: height,
                        slide: slide,
                        t: t,
                        totalDuration: meta.total_duration,
                        images: images
                    )
                }
            }
            CVPixelBufferUnlockBaseAddress(pb, [])

            let pts = CMTime(value: CMTimeValue(frame), timescale: fps)
            if !adaptor.append(pb, withPresentationTime: pts) {
                fatalError("Failed to append frame \(frame): \(String(describing: writer.error))")
            }

            if frame % (Int(fps) * 30) == 0 {
                let pct = Int(Double(frame) / Double(totalFrames) * 100.0)
                print("Progress: \(pct)% (\(frame)/\(totalFrames))")
                fflush(stdout)
            }
        }
    }

    writerInput.markAsFinished()
    let finishSem = DispatchSemaphore(value: 0)
    writer.finishWriting { finishSem.signal() }
    finishSem.wait()
    if writer.status != .completed {
        fatalError("Writer failed: \(String(describing: writer.error))")
    }
    print("Video track finished. Muxing audio...")

    // Mux video + audio via AVMutableComposition
    let comp = AVMutableComposition()
    let vAsset = AVURLAsset(url: videoOnlyURL)
    let aAsset = AVURLAsset(url: audioURL)

    let vTracks = vAsset.tracks(withMediaType: .video)
    let aTracks = aAsset.tracks(withMediaType: .audio)
    guard let vTrack = vTracks.first, let aTrack = aTracks.first else {
        fatalError("Missing video or audio track for muxing")
    }

    let compV = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
    let compA = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!

    let vRange = CMTimeRange(start: .zero, duration: vAsset.duration)
    let aDur = min(vAsset.duration, aAsset.duration)
    let aRange = CMTimeRange(start: .zero, duration: aDur)

    try compV.insertTimeRange(vRange, of: vTrack, at: .zero)
    try compA.insertTimeRange(aRange, of: aTrack, at: .zero)

    guard let exporter = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetPassthrough) else {
        fatalError("Cannot create exporter")
    }
    exporter.outputURL = finalVideoURL
    exporter.outputFileType = .mp4
    exporter.shouldOptimizeForNetworkUse = true

    let expSem = DispatchSemaphore(value: 0)
    exporter.exportAsynchronously { expSem.signal() }
    expSem.wait()

    if exporter.status != .completed {
        fatalError("Muxing failed: \(String(describing: exporter.error))")
    }

    try? FileManager.default.removeItem(at: videoOnlyURL)
    let attrs = try FileManager.default.attributesOfItem(atPath: finalVideoURL.path)
    let mb = Double((attrs[.size] as? NSNumber)?.int64Value ?? 0) / (1024.0 * 1024.0)
    print(String(format: "SUCCESS! Final video: %@ (%.2f MB)", finalVideoURL.path, mb))
}

try main()
