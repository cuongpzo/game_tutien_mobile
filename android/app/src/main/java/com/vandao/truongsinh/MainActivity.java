package com.vandao.truongsinh;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.SslErrorHandler;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

/**
 * Vỏ app Android cho game "Vấn Đạo Trường Sinh".
 * Toàn bộ game chạy trên server (https://chinhdopri.2bd.net/tutien/); app chỉ là cửa sổ WebView:
 *  - giữ Cookie + localStorage để thiết bị tin cậy tự đăng nhập lại,
 *  - chỉ cho phép mở trang của tên miền game, link ngoài mở bằng trình duyệt,
 *  - mất mạng → trang báo lỗi có nút "Thử lại".
 */
public class MainActivity extends Activity {

    private static final String RETRY_URL = "vandao://retry";
    private WebView web;
    private boolean showingError = false;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Window win = getWindow();
        win.setBackgroundDrawableResource(R.color.bg_dark);
        win.setStatusBarColor(Color.parseColor("#0D0B09"));
        win.setNavigationBarColor(Color.parseColor("#0D0B09"));
        win.addFlags(WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED);

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0D0B09"));
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#0D0B09"));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setLayoutParams(new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        root.addView(web);
        setContentView(root);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);          // localStorage: thiết bị tin cậy, khóa PoP, cài đặt
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false); // nhạc nền game
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setTextZoom(100);                    // không để cỡ chữ hệ thống làm vỡ bố cục game
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        // Giữ UA gốc của WebView (Chrome) và gắn thêm tên app để server nhận biết
        s.setUserAgentString(s.getUserAgentString() + " VanDaoApp/" + BuildConfig.VERSION_NAME + " (Android)");

        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, false);

        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new GameClient());

        if (savedInstanceState != null) {
            web.restoreState(savedInstanceState);
        } else {
            web.loadUrl(BuildConfig.GAME_URL);
        }
    }

    private boolean isGameUrl(Uri u) {
        if (u == null) return false;
        String host = u.getHost();
        return "https".equalsIgnoreCase(u.getScheme()) && host != null
                && (host.equalsIgnoreCase(BuildConfig.GAME_HOST) || host.equalsIgnoreCase("www." + BuildConfig.GAME_HOST));
    }

    private void openExternal(Uri u) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, u));
        } catch (ActivityNotFoundException ignored) {
        }
    }

    private void showError() {
        if (showingError) return;
        showingError = true;
        String html = "<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'>"
                + "<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1'>"
                + "<style>html,body{margin:0;height:100%;background:#0d0b09;color:#f3ce6c;font-family:sans-serif;}"
                + ".b{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;box-sizing:border-box}"
                + "h2{margin:12px 0 6px;font-size:20px}p{color:#d8c9a8;font-size:14px;line-height:1.5;max-width:300px}"
                + "a{margin-top:18px;display:inline-block;padding:12px 28px;border-radius:12px;border:1.5px solid #f3ce6c;"
                + "background:linear-gradient(180deg,#3a2c18,#1b140d);color:#f3ce6c;text-decoration:none;font-weight:bold;font-size:16px}"
                + "</style></head><body><div class='b'><div style='font-size:52px'>📡</div>"
                + "<h2>Mất kết nối linh mạch</h2>"
                + "<p>Không kết nối được tới Vấn Đạo Trường Sinh. Hãy kiểm tra Wi-Fi / 4G rồi thử lại.</p>"
                + "<a href='" + RETRY_URL + "'>🔄 Thử lại</a></div></body></html>";
        web.loadDataWithBaseURL(null, html, "text/html", "utf-8", null);
    }

    private void retry() {
        showingError = false;
        web.loadUrl(BuildConfig.GAME_URL);
    }

    private class GameClient extends WebViewClient {
        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
            Uri u = req.getUrl();
            if (RETRY_URL.equals(u.toString())) {
                retry();
                return true;
            }
            if (isGameUrl(u)) return false;   // trang game: mở trong app
            openExternal(u);                   // mọi trang khác: trình duyệt ngoài
            return true;
        }

        @Override
        public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
            if (req.isForMainFrame()) showError();
        }

        @Override
        public void onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
            handler.cancel(); // không bao giờ bỏ qua lỗi chứng chỉ
            showError();
        }

        @Override
        public void onPageFinished(WebView view, String url) {
            CookieManager.getInstance().flush();
        }
    }

    @Override
    public void onBackPressed() {
        if (!showingError && web.canGoBack()) {
            web.goBack();
            return;
        }
        new AlertDialog.Builder(this, android.R.style.Theme_Material_Dialog_Alert)
                .setTitle(R.string.exit_title)
                .setMessage(R.string.exit_msg)
                .setPositiveButton(R.string.exit_yes, (d, w) -> finish())
                .setNegativeButton(R.string.exit_no, null)
                .show();
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    protected void onPause() {
        // Trang game tự đồng bộ khi bị ẩn (visibilitychange/pagehide); lưu cookie ngay
        CookieManager.getInstance().flush();
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        web.resumeTimers();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.stopLoading();
            web.destroy();
        }
        super.onDestroy();
    }
}
