package com.qureo.botapp;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.view.View;
import android.widget.Button;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

public class MainActivity extends AppCompatActivity implements BotForegroundService.ServiceListener {

    private static final int REQ_NOTIF_PERMISSION = 2001;

    private TextView tvStatusBadge;
    private TextView tvSolvedCount;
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
        btnStartBot = findViewById(R.id.btnStartBot);
        btnStopBot = findViewById(R.id.btnStopBot);
        btnClearLog = findViewById(R.id.btnClearLog);
        svLog = findViewById(R.id.svLog);
        tvLog = findViewById(R.id.tvLog);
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
        Intent intent = new Intent(this, BotForegroundService.class);
        intent.setAction(BotForegroundService.ACTION_START);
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
