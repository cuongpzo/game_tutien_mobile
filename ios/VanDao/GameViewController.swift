import UIKit
import WebKit

/// Vỏ app iOS cho "Vấn Đạo Trường Sinh": WKWebView mở thẳng trang game.
/// - Dữ liệu web (cookie + localStorage) lưu bền vững → thiết bị tin cậy tự đăng nhập lại.
/// - Chỉ mở trang của tên miền game trong app; link khác mở bằng Safari.
/// - Mất mạng → màn hình báo lỗi có nút "Thử lại".
final class GameViewController: UIViewController, WKNavigationDelegate, WKUIDelegate {

    private var web: WKWebView!
    private let errorView = UIView()
    private let bg = UIColor(red: 13/255, green: 11/255, blue: 9/255, alpha: 1)
    private let gold = UIColor(red: 243/255, green: 206/255, blue: 108/255, alpha: 1)

    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { .portrait }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = bg

        let cfg = WKWebViewConfiguration()
        cfg.websiteDataStore = .default()                 // lưu bền vững cookie + localStorage
        cfg.allowsInlineMediaPlayback = true
        cfg.mediaTypesRequiringUserActionForPlayback = []  // nhạc nền game
        cfg.applicationNameForUserAgent = "Mobile/15E148 Safari/604.1 VanDaoApp/1.0 (iOS)"
        cfg.preferences.javaScriptCanOpenWindowsAutomatically = false

        web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.isOpaque = false
        web.backgroundColor = bg
        web.scrollView.backgroundColor = bg
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.allowsBackForwardNavigationGestures = false
        web.allowsLinkPreview = false
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        NSLayoutConstraint.activate([
            web.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            web.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            web.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor),
            web.bottomAnchor.constraint(equalTo: view.bottomAnchor),
        ])

        buildErrorView()
        load()
    }

    private func load() {
        errorView.isHidden = true
        web.load(URLRequest(url: GameConfig.url))
    }

    private func isGameURL(_ u: URL?) -> Bool {
        guard let u = u, u.scheme?.lowercased() == "https", let h = u.host?.lowercased() else { return false }
        return h == GameConfig.host || h == "www." + GameConfig.host
    }

    // MARK: - Màn hình mất mạng
    private func buildErrorView() {
        errorView.backgroundColor = bg
        errorView.isHidden = true
        errorView.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(errorView)
        NSLayoutConstraint.activate([
            errorView.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            errorView.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            errorView.topAnchor.constraint(equalTo: view.topAnchor),
            errorView.bottomAnchor.constraint(equalTo: view.bottomAnchor),
        ])
        let icon = UILabel(); icon.text = "📡"; icon.font = .systemFont(ofSize: 52)
        let title = UILabel(); title.text = "Mất kết nối linh mạch"
        title.font = .boldSystemFont(ofSize: 20); title.textColor = gold
        let msg = UILabel()
        msg.text = "Không kết nối được tới Vấn Đạo Trường Sinh.\nHãy kiểm tra Wi-Fi / 4G rồi thử lại."
        msg.numberOfLines = 0; msg.textAlignment = .center
        msg.font = .systemFont(ofSize: 14); msg.textColor = UIColor(white: 0.85, alpha: 1)
        let btn = UIButton(type: .system)
        btn.setTitle("🔄  Thử lại", for: .normal)
        btn.titleLabel?.font = .boldSystemFont(ofSize: 16)
        btn.setTitleColor(gold, for: .normal)
        btn.layer.borderColor = gold.cgColor; btn.layer.borderWidth = 1.5; btn.layer.cornerRadius = 12
        btn.contentEdgeInsets = UIEdgeInsets(top: 12, left: 28, bottom: 12, right: 28)
        btn.addTarget(self, action: #selector(retryTapped), for: .touchUpInside)
        let stack = UIStackView(arrangedSubviews: [icon, title, msg, btn])
        stack.axis = .vertical; stack.alignment = .center; stack.spacing = 12
        stack.translatesAutoresizingMaskIntoConstraints = false
        errorView.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.centerXAnchor.constraint(equalTo: errorView.centerXAnchor),
            stack.centerYAnchor.constraint(equalTo: errorView.centerYAnchor),
            stack.leadingAnchor.constraint(greaterThanOrEqualTo: errorView.leadingAnchor, constant: 24),
        ])
    }

    @objc private func retryTapped() { load() }

    private func showError() { errorView.isHidden = false }

    // MARK: - WKNavigationDelegate
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        let u = action.request.url
        if isGameURL(u) || u?.scheme == "about" || u?.scheme == "blob" || u?.scheme == "data" {
            decisionHandler(.allow)
            return
        }
        if let u = u, action.navigationType == .linkActivated || action.targetFrame?.isMainFrame == true {
            UIApplication.shared.open(u)
        }
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code != NSURLErrorCancelled { showError() }
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code != NSURLErrorCancelled { showError() }
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        load() // iOS giải phóng bộ nhớ trang → tải lại
    }

    // MARK: - WKUIDelegate (hộp thoại JS dự phòng)
    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "Hủy", style: .cancel) { _ in completionHandler(false) })
        a.addAction(UIAlertAction(title: "Đồng ý", style: .default) { _ in completionHandler(true) })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        // target=_blank: trang game mở ngay trong app, trang ngoài mở Safari
        if let u = navigationAction.request.url {
            if isGameURL(u) { webView.load(navigationAction.request) } else { UIApplication.shared.open(u) }
        }
        return nil
    }
}
