import Cocoa
import WebKit
import PDFKit

class PDFRenderer: NSObject, WKNavigationDelegate {
    let webView: WKWebView
    let outputURL: URL
    let userPassword: String?
    let pageWidth: CGFloat = 595.28   // A4 points at 72 dpi
    let pageHeight: CGFloat = 841.89  // A4 points at 72 dpi

    init(inputURL: URL, outputURL: URL, userPassword: String?) {
        self.outputURL = outputURL
        self.userPassword = userPassword
        let config = WKWebViewConfiguration()
        if #available(macOS 11.0, *) {
            config.preferences.setValue(true, forKey: "shouldPrintBackgrounds")
        }
        self.webView = WKWebView(frame: NSRect(x: 0, y: 0, width: 794, height: 1123), configuration: config)
        if #available(macOS 13.3, *) {
            self.webView.configuration.preferences.shouldPrintBackgrounds = true
        }
        super.init()
        self.webView.navigationDelegate = self
        self.webView.loadFileURL(inputURL, allowingReadAccessTo: inputURL.deletingLastPathComponent())
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.7) {
            let tmpURL = self.userPassword != nil
                ? URL(fileURLWithPath: self.outputURL.path + ".tmp.pdf")
                : self.outputURL

            let printInfo = NSPrintInfo.shared.copy() as! NSPrintInfo
            printInfo.paperSize = NSSize(width: self.pageWidth, height: self.pageHeight)
            printInfo.topMargin = 24
            printInfo.bottomMargin = 24
            printInfo.leftMargin = 24
            printInfo.rightMargin = 24
            printInfo.horizontalPagination = .fit
            printInfo.verticalPagination = .automatic
            printInfo.isHorizontallyCentered = true
            printInfo.isVerticallyCentered = false
            printInfo.jobDisposition = .save
            printInfo.dictionary()[NSPrintInfo.AttributeKey.jobSavingURL] = tmpURL

            let op = webView.printOperation(with: printInfo)
            op.showsPrintPanel = false
            op.showsProgressPanel = false
            op.runModal(for: NSWindow(), delegate: self, didRun: #selector(self.printOperationDidRun(_:success:contextInfo:)), contextInfo: nil)
        }
    }

    @objc func printOperationDidRun(_ op: NSPrintOperation, success: Bool, contextInfo: UnsafeMutableRawPointer?) {
        let tmpURL = self.userPassword != nil
            ? URL(fileURLWithPath: self.outputURL.path + ".tmp.pdf")
            : self.outputURL

        guard success, let doc = PDFDocument(url: tmpURL) else {
            fputs("Errore generazione PDF\n", stderr)
            exit(1)
        }

        if let pw = self.userPassword, !pw.isEmpty {
            let opts: [PDFDocumentWriteOption: Any] = [
                .userPasswordOption: pw,
                .ownerPasswordOption: pw + "_OWNER"
            ]
            guard doc.write(to: self.outputURL, withOptions: opts) else {
                fputs("Errore cifratura PDF con password\n", stderr)
                exit(1)
            }
            try? FileManager.default.removeItem(at: tmpURL)
            print("PDF CIFRATO OK: \(self.outputURL.path) (\(doc.pageCount) pagine, password attiva)")
        } else {
            print("PDF OK: \(self.outputURL.path) (\(doc.pageCount) pagine)")
        }
        exit(0)
    }
}

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("Uso: html2pdf <input.html> <output.pdf> [password]\n", stderr)
    exit(1)
}
let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let inURL = URL(fileURLWithPath: args[1])
let outURL = URL(fileURLWithPath: args[2])
let pw: String? = args.count >= 4 ? args[3] : nil
let renderer = PDFRenderer(inputURL: inURL, outputURL: outURL, userPassword: pw)
withExtendedLifetime(renderer) {
    app.run()
}
