package com.google.android.youtube;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

/**
 * Mock YouTube trigger. Primary path: start the playback foreground service that owns the
 * MediaSession. If a background FGS start is refused, fall back to a plain notification so
 * at least FlowMediaService's notification fallback path sees title/artist.
 * Trigger: adb shell am broadcast -n com.spotify.music/.TestReceiver --es title "YouTube Test Video" --es artist "Mock YouTube"
 */
public class TestReceiver extends BroadcastReceiver {
    static final String CHANNEL = "mock_media_fallback";

    @Override
    public void onReceive(Context context, Intent intent) {
        String title = intent != null ? intent.getStringExtra("title") : null;
        String artist = intent != null ? intent.getStringExtra("artist") : null;
        if (title == null) title = "YouTube Test Video";
        if (artist == null) artist = "Mock YouTube";
        try {
            Intent si = new Intent(context, MediaTestService.class);
            si.putExtra("title", title);
            si.putExtra("artist", artist);
            if (Build.VERSION.SDK_INT >= 26) {
                context.startForegroundService(si);
            } else {
                context.startService(si);
            }
        } catch (Throwable t) {
            // Android 15 denies a background FGS start from a broadcast receiver
            // ("Background started FGS: Disallowed"). Post a plain notification so the
            // listener still sees title/artist, and try to bring the activity up; if the
            // activity comes to the foreground it starts the mediaPlayback FGS (full
            // MediaSession). For guaranteed MEDIA STATE playing=true use: am start -n.
            postFallback(context, title, artist, t.getClass().getSimpleName());
            try {
                Intent ai = new Intent(context, TestActivity.class);
                ai.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                ai.putExtra("title", title);
                ai.putExtra("artist", artist);
                context.startActivity(ai);
            } catch (Throwable t2) {
                // background activity start blocked (BAL) — fallback notification stands
            }
        }
    }

    private static void postFallback(Context ctx, String title, String artist, String err) {
        NotificationManager nm = (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) {
            nm.createNotificationChannel(new NotificationChannel(
                    CHANNEL, "Mock media fallback", NotificationManager.IMPORTANCE_LOW));
        }
        Notification.Builder b = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(ctx, CHANNEL)
                : new Notification.Builder(ctx);
        b.setSmallIcon(android.R.drawable.ic_media_play)
                .setContentTitle(title)
                .setContentText(artist)
                .setSubText("fallback:" + err)
                .setCategory(Notification.CATEGORY_TRANSPORT)
                .setOngoing(true)
                .setOnlyAlertOnce(true);
        nm.notify(3002, b.build());
    }
}
