# GoogleSignIn Setup Guide for Flutter

## Changes Made

1. ✅ **Removed hardcoded placeholder clientId** from main.dart
   - The app now uses proper platform-specific configuration instead
   - Better error handling in `_loginWithGoogle()` method

2. ✅ **Updated Android build.gradle.kts files**
   - Added Google Services plugin to buildscript dependencies
   - Added Google Services plugin to app-level build configuration

3. ✅ **Created placeholder google-services.json** in `android/app/`
   - Requires replacement with actual Firebase configuration

## Next Steps to Complete Setup

### Step 1: Set Up Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select an existing one
3. Enable Google Sign-In method in Authentication > Sign-in method

### Step 2: Generate google-services.json (Android)
1. In Firebase Console, go to Project settings
2. Add Android app with package name: `com.example.flutterusvevents`
3. Download the generated `google-services.json` file
4. **Replace** the placeholder file at: `android/app/google-services.json`

### Step 3: Configure iOS (if building for iOS)
1. Download GoogleService-Info.plist from Firebase Console
2. Add it to your iOS project in Xcode:
   - Open `ios/Runner.xcworkspace`
   - Right-click on Runner project
   - Select "Add Files to Runner"
   - Select GoogleService-Info.plist
   - Ensure it's added to all targets

### Step 4: Set Up OAuth 2.0 Consent Screen
1. In [Google Cloud Console](https://console.cloud.google.com/)
2. Go to APIs & Services > OAuth consent screen
3. Configure the consent screen
4. Add test users if needed

### Step 5: Get OAuth 2.0 Credentials
1. In Google Cloud Console, go to Credentials
2. Create OAuth 2.0 Client ID for Android (if not created by Firebase)
3. Configure the signing certificate SHA-1 fingerprint:
   ```bash
   # Get your debug SHA-1 fingerprint:
   cd android
   .\gradlew.bat signingReport
   ```
4. Add the SHA-1 fingerprint to your Android OAuth client configuration

### Step 6: Verify pubspec.yaml
Ensure these dependencies are present:
```yaml
dependencies:
  flutter:
    sdk: flutter
  google_sign_in: ^7.2.0
  http: ^1.6.0
  shared_preferences: ^2.5.5
```

Run: `flutter pub get`

### Step 7: Test the App
```bash
# Get dependencies
flutter pub get

# Run on Android
flutter run

# Or run with specific device
flutter devices
flutter run -d <device-id>
```

## Troubleshooting

### Error: "Failed to obtain ID Token from Google"
- Check that GoogleService-Info.plist (iOS) or google-services.json (Android) is properly configured
- Verify the signing certificate fingerprint matches Google Cloud credentials

### Error: "No configuration found for…"
- Ensure google-services.json is in the correct location: `android/app/google-services.json`
- Rebuild the app: `flutter clean && flutter pub get && flutter run`

### Error: "The user cancelled the sign-in"
- This is expected when user cancels. Handle it gracefully (already done in code).

### Error: "Sign in with Google is not enabled…"
- Go to Firebase Console > Authentication > Sign-in method > Enable Google

## Security Note

⚠️ Never commit the actual `google-services.json` or `GoogleService-Info.plist` containing real credentials to public repositories. Add them to `.gitignore`:

```
# .gitignore
android/app/google-services.json
ios/GoogleService-Info.plist
```

## Backend Integration

Your app sends the Google ID Token to your backend at:
```
POST http://127.0.0.1:8000/api/auth/google
{
  "credential": "...idToken..."
}
```

Make sure your backend:
1. Verifies the Google ID Token
2. Returns an access_token in response
3. Is configured to accept requests from your app's domain

---

For more information, see:
- [Google Sign-In for Flutter](https://pub.dev/packages/google_sign_in)
- [Firebase Setup Guide](https://firebase.google.com/docs/auth/get-started)
