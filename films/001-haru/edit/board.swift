// Temporary drawing for the timing test. Run with Swift on macOS.
import AppKit
let rgb = CGColorSpaceCreateDeviceRGB()
let c = CGContext(data:nil,width:1280,height:720,bitsPerComponent:8,bytesPerRow:5120,
                  space:rgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.translateBy(x:0,y:720)
c.scaleBy(x:1,y:-1)
func ink(_ h:Int, _ a:CGFloat = 1) -> CGColor {
    CGColor(red:CGFloat(h>>16)/255, green:CGFloat((h>>8)&255)/255, blue:CGFloat(h&255)/255,alpha:a)
}
func point(_ x:CGFloat,_ y:CGFloat)->CGPoint { CGPoint(x:x,y:y) }
func wash(_ top:Int,_ bottom:Int,_ y:CGFloat,_ end:CGFloat) {
    let g = CGGradient(colorsSpace:rgb,colors:[ink(top),ink(bottom)] as CFArray, locations:nil)!
    c.drawLinearGradient(g,start:point(0,y),end:point(0,end),
                         options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
}
func shape(_ points:[CGFloat], _ top:Int,_ bottom:Int) {
    c.saveGState()
    let p = stride(from:0,to:points.count,by:2).map { point(points[$0],points[$0+1]) }
    c.addLines(between:p)
    c.closePath()
    c.clip()
    let ys = p.map{$0.y}
    wash(top,bottom,ys.min()!,ys.max()!)
    c.restoreGState()
}
func disc(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat,_ color:Int,_ a:CGFloat = 1) {
    c.setFillColor(ink(color,a))
    c.fillEllipse(in:CGRect(x:x-r,y:y-r,width:r*2,height:r*2))
}
var seed:UInt64 = 35
func rand()->CGFloat {
    seed = seed &* 6364136223846793005 &+ 1
    return CGFloat(seed >> 32) / 4294967296
}
wash(0x567178,0x111d25,0,435)
for i in 0...12 {
    let x = CGFloat(i)*120-125
    if i < 5 || i > 9 {
        shape([x,85,x+98,85,x+98,294,x,294],0x886146,0xe5a968)
        for j in 0...5 {
            let y = CGFloat(j)*37+93
            shape([x,y,x+98,y,x+98,y+5,x,y+5],0x584b40,0x584b40)
        }
    }
}
shape([0,0,1280,0,1280,85,0,42],0x14232b,0x1e292b)
for _ in 0..<460 {
    let x = rand()*1450-85
    let y = rand()*350-65
    if y < 32 || (x>240 && x<925) || x>1150 {
        disc(x,y,rand()*84+10,rand()>0.45 ? 0x273d39 : 0x10232b,0.65)
    }
}
for _ in 0..<50 {
    disc(rand()*1280,rand()*220,rand()*21+5,0xf6ca85,rand()*0.24)
}
let small = CGContext(data:nil,width:80,height:45,bitsPerComponent:8,bytesPerRow:320,
                      space:rgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
small.interpolationQuality = .high
small.draw(c.makeImage()!,in:CGRect(x:0,y:0,width:80,height:45))
func restore(_ image:CGImage) {
    c.saveGState()
    c.translateBy(x:0,y:720)
    c.scaleBy(x:1,y:-1)
    c.interpolationQuality = .high
    c.draw(image,in:CGRect(x:0,y:0,width:1280,height:720))
    c.restoreGState()
}
restore(small.makeImage()!)
shape([-20,412,580,361,1300,402,1300,730,-20,730],0x8c8981,0x35414a)
for _ in 0..<26000 {
    disc(rand()*1280,rand()*330+410,rand()*2.3,rand()>0.5 ? 0x171f28 : 0xd9ccb5,rand()*0.25)
}
c.setShadow(offset:.zero,blur:35,color:ink(0x0c1013))
shape([210,481,841,544,1250,510,815,426],0x141819,0x24252a)
c.setShadow(offset:.zero,blur:0,color:nil)
shape([260,359,835,380,835,542,260,489],0x160f0c,0x100d0b)
shape([835,380,1027,334,1027,470,835,542],0x160f0c,0x100d0b)
shape([236,252,838,278,838,527,236,475],0x28171a,0x662e1c)
shape([838,278,1041,211,1041,457,838,527],0x16141a,0x371d17)
for _ in 0..<80 {
    let y = rand()*150+316
    let x = 240+rand()*480
    c.setStrokeColor(ink(0xef8147,rand()*0.1))
    c.move(to:point(x,y)); c.addLine(to:point(x+rand()*115,y+6)); c.strokePath()
}
shape([236,458,838,508,1041,440,1041,442,838,510,236,460],0xb38649,0x946037)
shape([228,228,841,250,841,308,228,283],0x804332,0x391811)
shape([841,250,1048,196,1048,245,841,308],0x3c2420,0x170f10)
shape([228,228,420,183,1048,196,841,250],0xa76543,0x545059)
shape([228,228,841,250,841,253,228,231],0xf8c38a,0xbb7a43)
for y:CGFloat in [268,274] {
    shape([228,y,841,y+25,1048,y-36,1048,y-34,841,y+27,228,y+2],0x6b432f,0xe3ac69)
}
shape([423,342,637,354,637,446,423,431],0xd0a062,0x735136)
shape([427,346,633,358,633,442,427,427],0x211d1d,0x3c3430)
for x:CGFloat in [439,621] {
    for y:CGFloat in [359,417] { disc(x,y+(x-439)*0.06,3,0xbe945e) }
}
for x:CGFloat in [485,575] {
    let y:CGFloat = x==485 ? 390 : 396
    disc(x,y,25,0x936a43); disc(x,y-2,24,0xc89c64)
    disc(x,y,21,0x0c0d10); disc(x,y-3,17,0x21242a); disc(x-5,y-10,4,0x778082)
}
let base = c.makeImage()!
for state in ["dark","red","green"] {
    restore(base)
    if state != "dark" {
        let green = state=="green"
        let x:CGFloat = green ? 485 : 575
        let y:CGFloat = green ? 390 : 396
        let color = green ? 0x38ffa2 : 0xff3e12
        for r in 18...90 { disc(x,y,CGFloat(r),color,0.009*CGFloat(91-r)/73) }
        disc(x,y,18,color); disc(x,y,14,green ? 0xc2ffdd : 0xff976c)
    }
    let frame = c.makeImage()!
    let bytes = NSBitmapImageRep(cgImage:frame).representation(using:.png,properties:[:])!
    try bytes.write(to:URL(fileURLWithPath:CommandLine.arguments[1]+"/"+state+".png"))
}
