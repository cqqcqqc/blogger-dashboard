import Cocoa
import WebKit

class AppDelegate: NSObject, NSApplicationDelegate, WKNavigationDelegate {
    var window: NSWindow!
    var webView: WKWebView!
    var backend: Process?
    let BASE = "博主运营中台"  // placeholder, replaced below

    func applicationDidFinishLaunching(_ notification: Notification) {
        // 1) 启动本地 Flask 后端
        startBackend()

        let style: NSWindow.StyleMask = [.titled, .closable, .miniaturizable, .resizable]
        window = NSWindow(
            contentRect: NSRect(x: 0, y: 0, width: 1280, height: 820),
            styleMask: style, backing: .buffered, defer: false)
        window.title = "博主运营中台"
        window.center()
        window.isReleasedWhenClosed = false

        let config = WKWebViewConfiguration()
        webView = WKWebView(frame: window.contentView!.bounds, configuration: config)
        webView.autoresizingMask = [.width, .height]
        webView.navigationDelegate = self
        window.contentView = webView

        // 2) 等后端就绪后再加载页面（避免白屏）
        loadWhenBackendReady()

        window.makeKeyAndOrderFront(nil)
        NSApp.setActivationPolicy(.regular)
        NSApp.activate(ignoringOtherApps: true)
    }

    func loadWhenBackendReady() {
        // 先显示一个加载提示页，避免空白
        let loadingHTML = "<html><body style='font-family:-apple-system;display:flex;align-items:center;justify-content:center;height:100vh;background:#f5f3ff;color:#7c3aed;font-size:16px'>正在启动运营中台…</body></html>"
        webView.loadHTMLString(loadingHTML, baseURL: nil)

        // 纯异步轮询后端，最多等 10 秒，不阻塞主线程
        var tries = 0
        Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { timer in
            tries += 1
            let task = URLSession.shared.dataTask(with: URL(string: "http://127.0.0.1:5057/api/config")!) { _, resp, _ in
                DispatchQueue.main.async {
                    if let http = resp as? HTTPURLResponse, http.statusCode == 200 {
                        timer.invalidate()
                        var r = URLRequest(url: URL(string: "http://127.0.0.1:5057/")!)
                        r.timeoutInterval = 15
                        self.webView.load(r)
                    } else if tries >= 20 {
                        timer.invalidate()
                        self.webView.loadHTMLString("<html><body style='font-family:-apple-system;display:flex;align-items:center;justify-content:center;height:100vh;background:#fff;color:#b91c1c;font-size:15px;text-align:center;padding:20px'>后端启动超时，请完全退出 App 后重新打开。<br><br>（数据没有丢失，只是服务没起来）</body></html>", baseURL: nil)
                    }
                }
            }
            task.resume()
        }
    }

    func startBackend() {
        // 定位 server/server.py（与 app 同级目录）
        let exeURL = URL(fileURLWithPath: Bundle.main.executablePath!)
        let macosDir = exeURL.deletingLastPathComponent()
        let contentsDir = macosDir.deletingLastPathComponent()
        let resourcesDir = contentsDir.appendingPathComponent("Resources")
        // server.py 放在 Resources/server/server.py
        let serverDir = resourcesDir.appendingPathComponent("server")
        let serverPy = serverDir.appendingPathComponent("server.py")

        // 直接启动后端（若端口已被占用，Flask 会自动退出，不影响现有后端服务）

        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
        p.arguments = [serverPy.path]
        p.currentDirectoryURL = serverDir
        p.terminationHandler = { proc in
            print("backend exited with code \(proc.terminationStatus)")
        }
        backend = p
        do {
            try p.run()
            print("backend started, pid \(p.processIdentifier)")
        } catch {
            print("failed to start backend: \(error)")
        }
    }

    func applicationWillTerminate(_ notification: Notification) {
        backend?.terminate()
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        return true
    }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.run()
