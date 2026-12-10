package com.qureo.botapp;

import android.Manifest;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

public class MainActivity extends AppCompatActivity implements BotForegroundService.ServiceListener {

    private static final String PREFS_NAME = "qureo_bot_prefs";
    private static final String KEY_MAIN_TOKEN = "main_bot_token";
    private static final String KEY_NOTIFY_TOKEN = "notify_bot_token";
    private static final String KEY_ADMIN_CHAT_ID = "admin_chat_id";

    private static final String DEFAULT_MAIN_TOKEN = "9234880068:AAHJOr26XKZbb_uBCPg3uKvx1SATcANnPXQ";
    private static final String DEFAULT_NOTIFY_TOKEN = "6879775451:AAFhOcgDFwM5QGwha_tlt9p7IvZ9VXHmkXU";
    private static final String DEFAULT_ADMIN_CHAT_ID = "1087638857";

    private static final int REQ_NOTIF_PERMISSION = 2001;

    private TextView tvStatusBadge;
    private TextView tvSolvedCount;
    private EditText etMainToken;
    private EditText etNotifyToken;
    private EditText etAdminChatId;
    private Button btnStartBot;
    private Button btnStopBot;
    private TextView btnClearLog;
    private ScrollView svLog;
    private TextView tvLog;

    private final Handler mainHandler = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        initViews();
        loadSavedConfig();
        setupListeners();
        requestNotificationPermissionIfNeeded();
    }

    @Override
    protected void onStart() {
        super.onStart();
        BotForegroundService.setListener(this);
    }

    @Override
    protected void onStop() {
        BotForegroundService.setListener(null);
        super.onStop();
    }

    private void initViews() {
        tvStatusBadge = findViewById(R.id.tvStatusBadge);
        tvSolvedCount = findViewById(R.id.tvSolvedCount);
        etMainToken = findViewById(R.id.etMainToken);
        etNotifyToken = findViewById(R.id.etNotifyToken);
        etAdminChatId = findViewById(R.id.etAdminChatId);
        btnStartBot = findViewById(R.id.btnStartBot);
        btnStopBot = findViewById(R.id.btnStopBot);
        btnClearLog = findViewById(R.id.btnClearLog);
        svLog = findViewById(R.id.svLog);
        tvLog = findViewById(R.id.tvLog);
    }

    private void loadSavedConfig() {
        SharedPreferences prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);
        etMainToken.setText(prefs.getString(KEY_MAIN_TOKEN, DEFAULT_MAIN_TOKEN));
        etNotifyToken.setText(prefs.getString(KEY_NOTIFY_TOKEN, DEFAULT_NOTIFY_TOKEN));
        etAdminChatId.setText(prefs.getString(KEY_ADMIN_CHAT_ID, DEFAULT_ADMIN_CHAT_ID));
    }

    private void saveConfig(String mainToken, String notifyToken, String adminChatId) {
        getSharedPreferences(PREFS_NAME, MODE_PRIVATE)
                .edit()
                .putString(KEY_MAIN_TOKEN, mainToken)
                .putString(KEY_NOTIFY_TOKEN, notifyToken)
                .putString(KEY_ADMIN_CHAT_ID, adminChatId)
                .apply();
    }

    private void setupListeners() {
        btnStartBot.setOnClickListener(v -> startBotService());
        btnStopBot.setOnClickListener(v -> stopBotService());
        btnClearLog.setOnClickListener(v -> BotForegroundService.clearLogs());
    }

    private void requestNotificationPermissionIfNeeded() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                    != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(
                        this,
                        new String[]{Manifest.permission.POST_NOTIFICATIONS},
                        REQ_NOTIF_PERMISSION
                );
            }
        }
    }

    private void startBotService() {
        String mainToken = etMainToken.getText().toString().trim();
        String notifyToken = etNotifyToken.getText().toString().trim();
        String adminChatId = etAdminChatId.getText().toString().trim();

        if (TextUtils.isEmpty(mainToken)) {
            etMainToken.setError("أدخل توكن البوت الرئيسي");
            return;
        }

        if (!TextUtils.isEmpty(notifyToken) && TextUtils.isEmpty(adminChatId)) {
            etAdminChatId.setError("أدخل معرف تليجرام لاستلام الإشعارات");
            return;
        }

        if (!TextUtils.isEmpty(adminChatId)) {
            try {
                Long.parseLong(adminChatId);
            } catch (NumberFormatException e) {
                etAdminChatId.setError("المعرف يجب أن يكون رقماً صحيحاً");
                return;
            }
        }

        saveConfig(mainToken, notifyToken, adminChatId);

        Intent intent = new Intent(this, BotForegroundService.class);
        intent.setAction(BotForegroundService.ACTION_START);
        intent.putExtra(BotForegroundService.EXTRA_MAIN_TOKEN, mainToken);
        intent.putExtra(BotForegroundService.EXTRA_NOTIFY_TOKEN, notifyToken);
        intent.putExtra(BotForegroundService.EXTRA_ADMIN_CHAT_ID, adminChatId);

        ContextCompat.startForegroundService(this, intent);
        Toast.makeText(this, "جاري تشغيل البوت...", Toast.LENGTH_SHORT).show();
    }

    private void stopBotService() {
        Intent intent = new Intent(this, BotForegroundService.class);
        intent.setAction(BotForegroundService.ACTION_STOP);
        startService(intent);
        Toast.makeText(this, "جاري إيقاف البوت...", Toast.LENGTH_SHORT).show();
    }

    @Override
    public void onStateChanged(boolean running, int solvedCount) {
        mainHandler.post(() -> {
            tvSolvedCount.setText(String.valueOf(solvedCount));
            if (running) {
                tvStatusBadge.setText("شغال");
                tvStatusBadge.setTextColor(ContextCompat.getColor(this, R.color.accent_green));
            } else {
                tvStatusBadge.setText("متوقف");
                tvStatusBadge.setTextColor(ContextCompat.getColor(this, R.color.text_muted));
            }

            btnStartBot.setEnabled(!running);
            btnStartBot.setAlpha(running ? 0.5f : 1.0f);

            btnStopBot.setEnabled(running);
            btnStopBot.setAlpha(running ? 1.0f : 0.5f);

            etMainToken.setEnabled(!running);
            etNotifyToken.setEnabled(!running);
            etAdminChatId.setEnabled(!running);
        });
    }

    @Override
    public void onLogUpdated(String fullLogText) {
        mainHandler.post(() -> {
            if (TextUtils.isEmpty(fullLogText)) {
                tvLog.setText("جاهز للتشغيل...");
            } else {
                tvLog.setText(fullLogText);
                svLog.post(() -> svLog.fullScroll(View.FOCUS_DOWN));
            }
        });
    }
}
