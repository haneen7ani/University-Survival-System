# University Survival System (Flutter)

Mobile frontend for the University Survival System. It currently runs on sample
data, so every screen works without a backend.

## Run it

This folder holds the app code (`lib/` and `pubspec.yaml`) without the Android
and iOS platform folders. Generate those once with Flutter:

```bash
flutter create university_survival_system
```

Then copy this folder's `lib/`, `pubspec.yaml` and `analysis_options.yaml` over
the new project (replace the existing ones), delete the default
`test/widget_test.dart`, and run:

```bash
cd university_survival_system
flutter pub get
flutter run
```

The app uses `google_fonts`, which downloads Inter and Plus Jakarta Sans on
first launch, so the first run needs an internet connection.

## Structure

```
lib/
  main.dart                 app entry, theme
  theme/app_theme.dart      colors, text styles, Material theme
  data/sample_data.dart     sample courses, grades, options (replace with API)
  widgets/                  shared card/header widgets and the Pip mascot
  screens/
    setup_screen.dart       university / faculty / program / level
    app_shell.dart          bottom navigation (5 tabs)
    home_screen.dart        dashboard
    courses_screen.dart     courses for the chosen level
    gpa_screen.dart         working GPA calculator
    planner_screen.dart     week strip, sessions, deadlines
    guide_screen.dart       university guide and FAQs
    companion_screen.dart   gamification (Pip, quests, badges)
```

## Profile photo permissions

The profile photo uses the `image_picker` package. After `flutter create`:

- **iOS:** add these keys to `ios/Runner/Info.plist`:
  `NSPhotoLibraryUsageDescription` and `NSCameraUsageDescription`, each with a
  short sentence explaining why the app needs it.
- **Android:** nothing extra for the gallery. Camera works out of the box.
- **Web:** gallery only (the camera option is hidden).

## What works now

- Profile: pick Male or Female and the avatar icon changes; add a photo from the
  gallery or camera instead (camera badge on the avatar, in Setup and Profile).
  The avatar on Home opens the Profile screen. The photo is kept in memory only
  until storage and the backend are added.

- Setup: each field opens a picker; Continue opens the app.
- GPA calculator: change any grade or add a course and both GPAs recalculate
  (4.0 scale, previous 34 credit hours at 3.32).
- Home: tick tasks, open the companion, jump to other tabs from the cards.
- Planner, Guide, Courses: static content with working selection and expanding FAQs.

## Next steps

1. Backend and database (universities, faculties, programs, courses, users).
2. Replace `sample_data.dart` with API calls.
3. Task form and local notifications for deadlines.
4. XP and quests driven by completed tasks.
