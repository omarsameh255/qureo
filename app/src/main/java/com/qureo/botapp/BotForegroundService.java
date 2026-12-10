package com.qureo.botapp;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import java.util.ArrayDeque;
import java.util.Deque;

public class BotForegroundService extends Service {

    public static final String ACTION_START = "com.qureo.botapp.ACTION_START";
    public static final String ACTION_STOP = "com.qureo.botapp.ACTION_STOP";

    public static final String EXTRA_MAIN_TOKEN = "extra_main_token";
    public static final String EXTRA_NOTIFY_TOKEN = "extra_notify_token";
    public static final String EXTRA_ADMIN_CHAT_ID = "extra_admin_chat_id";

    private static final String CHANNEL_ID = "qureo_bot_channel";
    private static final int NOTIFICATION_ID = 1001;
    private static final int MAX_LOG_LINES = 500;

    public interface ServiceListener {
        void onStateChanged(boolean running, int solvedCount);
        void onLogUpdated(String fullLogText);
    }

    public static class PythonBridge {
        public void onLog(String line) {
            appendLog(line);
        }

        public void onSolved(String studentId) {
            incrementSolvedCount();
        }
    }

    private static final Object STATE_LOCK = new Object();
    private static final Deque<String> LOG_BUFFER = new ArrayDeque<>();
    private static boolean sRunning = false;
    private static int sSolvedCount = 0;
    private static ServiceListener sListener = null;

    private PowerManager.WakeLock wakeLock;
    private Thread botThread;

    public static void setListener(ServiceListener listener) {
        synchronized (STATE_LOCK) {
            sListener = listener;
            if (listener != null) {
                listener.onStateChanged(sRunning, sSolvedCount);
                listener.onLogUpdated(getBufferedLogsLocked());
            }
        }
    }

    public static void clearLogs() {
        synchronized (STATE_LOCK) {
            LOG_BUFFER.clear();
            if (sListener != null) {
                sListener.onLogUpdated("");
            }
        }
    }

    public static boolean isBotRunning() {
        synchronized (STATE_LOCK) {
            return sRunning;
        }
    }

    private static void appendLog(String line) {
        if (line == null) {
            return;
        }
        synchronized (STATE_LOCK) {
            if (LOG_BUFFER.size() >= MAX_LOG_LINES) {
                LOG_BUFFER.removeFirst();
            }
            LOG_BUFFER.addLast(line);
            if (sListener != null) {
                sListener.onLogUpdated(getBufferedLogsLocked());
            }
        }
    }

    private static void incrementSolvedCount() {
        synchronized (STATE_LOCK) {
            sSolvedCount++;
            if (sListener != null) {
                sListener.onStateChanged(sRunning, sSolvedCount);
            }
        }
    }

    private static void setRunningState(boolean running) {
        synchronized (STATE_LOCK) {
            sRunning = running;
            if (sListener != null) {
                sListener.onStateChanged(sRunning, sSolvedCount);
            }
        }
    }

    private static String getBufferedLogsLocked() {
        if (LOG_BUFFER.isEmpty()) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        for (String line : LOG_BUFFER) {
            if (sb.length() > 0) {
                sb.append('\n');
            }
            sb.append(line);
        }
        return sb.toString();
    }

    @Override
    public void onCreate() {
        super.onCreate();
        createNotificationChannel();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String action = intent != null ? intent.getAction() : ACTION_START;

        if (ACTION_STOP.equals(action)) {
            stopBotAndService();
            return START_NOT_STICKY;
        }

        String mainToken = intent != null ? intent.getStringExtra(EXTRA_MAIN_TOKEN) : null;
        String notifyToken = intent != null ? intent.getStringExtra(EXTRA_NOTIFY_TOKEN) : null;
        String adminChatId = intent != null ? intent.getStringExtra(EXTRA_ADMIN_CHAT_ID) : null;

        startAsForeground("البوت يعمل الآن في الخلفية...");

        synchronized (STATE_LOCK) {
            if (sRunning && botThread != null && botThread.isAlive()) {
                appendLog("⚠️ البوت يعمل بالفعل.");
                return START_STICKY;
            }
            sRunning = true;
        }
        setRunningState(true);
        acquireWakeLock();

        final String finalMainToken = mainToken != null ? mainToken.trim() : "";
        final String finalNotifyToken = notifyToken != null ? notifyToken.trim() : "";
        final String finalAdminChatId = adminChatId != null ? adminChatId.trim() : "";

        botThread = new Thread(() -> {
            try {
                if (!Python.isStarted()) {
                    Python.start(new AndroidPlatform(getApplicationContext()));
                }
                Python py = Python.getInstance();
                PyObject runner = py.getModule("bot_runner");
                PythonBridge bridge = new PythonBridge();
                runner.callAttr(
                        "start_bot",
                        finalMainToken,
                        finalNotifyToken,
                        finalAdminChatId,
                        getFilesDir().getAbsolutePath(),
                        bridge,
                        bridge
                );
            } catch (Exception e) {
                appendLog("❌ خطأ أثناء تشغيل بايثون: " + e.getMessage());
            } finally {
                setRunningState(false);
                releaseWakeLock();
                stopForegroundCompat();
                stopSelf();
            }
        }, "QureoBotWorker");
        botThread.start();

        return START_STICKY;
    }

    private void stopBotAndService() {
        appendLog("⏳ جاري إيقاف البوت...");
        new Thread(() -> {
            try {
                if (Python.isStarted()) {
                    PyObject runner = Python.getInstance().getModule("bot_runner");
                    runner.callAttr("stop_bot");
                }
            } catch (Exception e) {
                appendLog("⚠️ خطأ أثناء الإيقاف: " + e.getMessage());
            } finally {
                setRunningState(false);
                releaseWakeLock();
                stopForegroundCompat();
                stopSelf();
            }
        }, "QureoBotStopper").start();
    }

    private void startAsForeground(String contentText) {
        Notification notification = buildNotification(contentText);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC);
        } else {
            startForeground(NOTIFICATION_ID, notification);
        }
    }

    private void stopForegroundCompat() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            stopForeground(STOP_FOREGROUND_REMOVE);
        } else {
            stopForeground(true);
        }
    }

    private Notification buildNotification(String contentText) {
        Intent openIntent = new Intent(this, MainActivity.class);
        openIntent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pendingOpen = PendingIntent.getActivity(
                this,
                0,
                openIntent,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
        );

        Intent stopIntent = new Intent(this, BotForegroundService.class);
        stopIntent.setAction(ACTION_STOP);
        PendingIntent pendingStop = PendingIntent.getService(
                this,
                1,
                stopIntent,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
        );

        return new NotificationCompat.Builder(this, CHANNEL_ID)
                .setContentTitle("Qureo Telegram Bot")
                .setContentText(contentText)
                .setSmallIcon(android.R.drawable.ic_dialog_info)
                .setOngoing(true)
                .setContentIntent(pendingOpen)
                .addAction(android.R.drawable.ic_media_pause, "إيقاف", pendingStop)
                .build();
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID,
                    "Qureo Bot Service",
                    NotificationManager.IMPORTANCE_LOW
            );
            channel.setDescription("تشغيل بوت تليجرام كوريو في الخلفية");
            NotificationManager manager = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            if (manager != null) {
                manager.createNotificationChannel(channel);
            }
        }
    }

    private void acquireWakeLock() {
        if (wakeLock == null) {
            PowerManager pm = (PowerManager) getSystemService(Context.POWER_SERVICE);
            if (pm != null) {
                wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "QureoBotApp::BotWakeLock");
                wakeLock.setReferenceCounted(false);
            }
        }
        if (wakeLock != null && !wakeLock.isHeld()) {
            wakeLock.acquire();
        }
    }

    private void releaseWakeLock() {
        if (wakeLock != null && wakeLock.isHeld()) {
            try {
                wakeLock.release();
            } catch (Exception ignored) {
            }
        }
    }

    @Override
    public void onDestroy() {
        try {
            if (Python.isStarted()) {
                Python.getInstance().getModule("bot_runner").callAttr("stop_bot");
            }
        } catch (Exception ignored) {
        }
        setRunningState(false);
        releaseWakeLock();
        super.onDestroy();
    }

    @Nullable
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
