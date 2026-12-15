import AppKit
import Foundation

let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let json = try Data(contentsOf: dir.appendingPathComponent("timeline.json"))
struct Shot: Decodable {
    let key: String
    let text: String
    let card: String
}
let shots = try JSONDecoder().decode([Shot].self, from: json)
let ivory = NSColor(srgbRed:0.99,green:0.96,blue:0.885,alpha:1)
let amber = NSColor(srgbRed:0.88,green:0.70,blue:0.43,alpha:1)
let cs = CGColorSpaceCreateDeviceRGB()
for shot in shots where !shot.text.isEmpty {
    let bmp = NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1280,pixelsHigh:720,bitsPerSample:8,
                 samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    NSGraphicsContext.saveGraphicsState()
    let ctx=NSGraphicsContext(bitmapImageRep:bmp)!
    NSGraphicsContext.current=ctx
    let g=ctx.cgContext
    func write(_ text: String,_ y:CGFloat,_ size:CGFloat,_ family:String="Baskerville",_ spacing:CGFloat=0.2,_ color:NSColor=ivory) {
        let font=NSFont(name:family,size:size) ?? NSFont.systemFont(ofSize:size)
        let attrs: [NSAttributedString.Key:Any] = [.font:font,.kern:spacing,.foregroundColor:color]
        let label=NSAttributedString(string:text,attributes:attrs)
        let width=label.size().width
        precondition(width<1192,"Overlong line \(text)")
        label.draw(at:CGPoint(x:(1280-width)/2,y:y-label.size().height/2))
    }
    let lines=shot.text.split(separator:"\n").map(String.init)
    if shot.card=="title" || shot.card=="end" {
        write(shot.text,shot.card=="title" ? 360 : 440,84,"Baskerville",3.2)
        if shot.card=="end" {
            write("H A R U     ·     F I L M   0 0 1",343,17,"HelveticaNeue",0.6,amber)
            write("Created with OpenAI, Blender and FFmpeg",280,24,"Baskerville-Italic",0.4)
        }
    } else if shot.card=="thought" {
        for (n,line) in lines.enumerated() {
            write(line,360+CGFloat(lines.count-1)*26-CGFloat(n)*52,41,"Baskerville-Italic")
        }
    } else {
        let gradient=CGGradient(colorsSpace:cs,colors:[CGColor(gray:0,alpha:0.92),CGColor(gray:0,alpha:0.63),CGColor(gray:0,alpha:0)] as CFArray,locations:[0,0.37,1])!
        g.drawLinearGradient(gradient,start:.zero,end:CGPoint(x:0,y:lines.count==2 ? 224:167),options:[])
        g.setShadow(offset:CGSize(width:0,height:-1),blur:4,color:CGColor(gray:0,alpha:1))
        for (n,line) in lines.enumerated(){
            write(line,59+CGFloat(lines.count-1-n)*43,37,"Baskerville")
        }
    }
    NSGraphicsContext.restoreGraphicsState()
    try bmp.representation(using:.png,properties:[:])!.write(to:dir.appendingPathComponent("letters/"+shot.key+".png"))
}
