# Keep Chaquopy and Bot classes unobfuscated if ProGuard is enabled later
-keep class com.chaquo.python.** { *; }
-keep class com.qureo.botapp.** { *; }
