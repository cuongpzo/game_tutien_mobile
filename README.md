# Vấn Đạo Trường Sinh — App Android & iOS

App là "cửa sổ" mở thẳng game tại **https://chinhdopri.2bd.net/tutien/**. Toàn bộ game vẫn chạy trên server; sửa game trên server thì app tự nhận bản mới, **không cần build lại app**.

| Nền tảng | Thư mục | Công nghệ |
|---|---|---|
| Android 7.0+ | `android/` | Java + WebView, không thư viện ngoài (APK ~1 MB) |
| iOS 14+ (iPhone/iPad) | `ios/` | Swift + WKWebView |

Tính năng chung:
- Giữ Cookie + localStorage → thiết bị đã "Tin cậy" tự đăng nhập lại, không phải gõ mật khẩu.
- Chỉ mở trang thuộc `chinhdopri.2bd.net` trong app; link khác mở bằng trình duyệt ngoài.
- Chỉ HTTPS, không bỏ qua lỗi chứng chỉ.
- Mất mạng → màn hình "Mất kết nối linh mạch" + nút **Thử lại**.
- Khóa màn hình dọc, nền tối, nhạc nền phát được, chữ không bị phóng theo cỡ chữ hệ thống.
- User-Agent thêm đuôi `VanDaoApp/<phiên bản> (Android|iOS)` để server nhận biết.

Đổi tên miền game: Android `android/app/build.gradle` (`GAME_URL`, `GAME_HOST`), iOS `ios/VanDao/Config.swift`.

---

## Tự động Build & Release trên GitHub (không cần máy Mac)

Workflow `.github/workflows/release.yml` build **APK (Android)** + **IPA (iOS, trên máy macOS của GitHub)** rồi tự tạo một **GitHub Release** đính kèm cả 2 file. Chạy khi:

| Cách | Tên Release |
|---|---|
| Đẩy code app (`android/`, `ios/`, `VERSION`) lên `main` | `v<VERSION>.<số lần chạy>`, vd `v1.0.7` |
| Đẩy tag: `git tag v1.2.0` → `git push origin v1.2.0` | `v1.2.0` |
| Tab **Actions → Build & Release → Run workflow** (có ô ghi chú phát hành) | `v<VERSION>.<số lần chạy>` |

- Muốn lên "1.1.x": sửa file `VERSION` thành `1.1` rồi đẩy lên.
- `versionCode` Android / số build iOS = `100 + số lần chạy`, luôn tăng nên cài đè được bản cũ.
- Tải về: trang repo → **Releases** (cột phải).

### Ký APK Android trên GitHub (khuyến nghị)
Không có khóa ký, workflow vẫn phát hành nhưng APK ký bằng khóa **debug tạm** (tên file có đuôi `-debug`, mỗi lần chạy một khóa khác nên **không cài đè được**). Để GitHub build bản release ký đúng khóa (cập nhật đè được lên bản đã cài):
1. Trên máy Windows: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("android\keystore\vandao-release.jks")) | Set-Clipboard`
2. GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - `ANDROID_KEYSTORE_BASE64` = nội dung vừa copy
   - `ANDROID_KEYSTORE_PASSWORD` = giá trị `storePassword` trong `android/keystore.properties`

> ⚠️ Khóa ký `android/keystore/vandao-release.jks` + `android/keystore.properties` **chỉ nằm trên máy**, không đưa lên GitHub. Hãy sao lưu cẩn thận: mất khóa thì không thể phát hành bản cập nhật đè lên app đã cài.

### Cài app iOS lên iPhone
File `.ipa` từ GitHub **chưa ký** — iPhone chỉ cài app đã ký. Hai cách:
1. **Miễn phí (Apple ID thường)**: dùng [Sideloadly](https://sideloadly.io) hoặc AltStore trên Windows, cắm iPhone, chọn file `.ipa`, đăng nhập Apple ID → công cụ tự ký và cài. Chứng chỉ hết hạn sau **7 ngày** (cài lại để gia hạn), tối đa 3 app/Apple ID. iPhone iOS 16+ cần bật *Cài đặt → Quyền riêng tư & Bảo mật → Chế độ nhà phát triển*.
2. **Tài khoản Apple Developer (99 USD/năm)**: phát hành qua **TestFlight** / App Store, không hết hạn 7 ngày. Khi có tài khoản, có thể bổ sung bước ký + đẩy TestFlight vào workflow.

---

## Build Android trên máy Windows này
Đã cài: Android SDK `D:\Android\Sdk`, Gradle `D:\Android\gradle-8.11.1`, JDK 23.

```powershell
cd D:\APK_Source_Game\php_game_tutien\Game_Mobile\android
$env:JAVA_HOME='C:\Program Files\Java\jdk-23'
$env:JAVA_TOOL_OPTIONS='-Djdk.net.unixdomain.tmpdir=D:\Android\tmp'
.\gradlew.bat assembleRelease
```
APK ra ở `android/app/build/outputs/apk/release/app-release.apk`.
(`JAVA_TOOL_OPTIONS` bắt buộc trên máy này: Java 23 không tạo được socket nội bộ trong thư mục TEMP mặc định → lỗi *Unable to establish loopback connection*.)

Nâng phiên bản app: `versionCode` (+1 mỗi bản) & `versionName` trong `android/app/build.gradle`; iOS `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` trong `ios/VanDao.xcodeproj/project.pbxproj`.

## Logo
Vẽ bằng code: `python tools/make_icons.py` → sinh lại toàn bộ icon (Android mipmap/adaptive, iOS AppIcon 1024, splash) và `branding/logo_1024.png`.
