package com.google.android.apps.maps;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

/**
 * Mock Google Maps navigation notification source.
 * Trigger: adb shell am broadcast -n app.organicmaps/.TestReceiver --es title "Over 120 m" \
 *              --es text "Sla rechtsaf" --es subText "Dorpsstraat"
 */
public class TestReceiver extends BroadcastReceiver {
    static final String CHANNEL = "mock_nav";

    @Override
    public void onReceive(Context context, Intent intent) {
        String title = intent != null ? intent.getStringExtra("title") : null;
        String text = intent != null ? intent.getStringExtra("text") : null;
        String subText = intent != null ? intent.getStringExtra("subText") : null;
        post(context, title, text, subText);
    }

    static void post(Context ctx, String title, String text, String subText) {
        if (title == null) title = "Over 120 m";
        if (text == null) text = "Sla rechtsaf";
        if (subText == null) subText = "Dorpsstraat";
        NotificationManager nm = (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel ch = new NotificationChannel(
                    CHANNEL, "Mock navigation", NotificationManager.IMPORTANCE_HIGH);
            nm.createNotificationChannel(ch);
        }
        Notification.Builder b = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(ctx, CHANNEL)
                : new Notification.Builder(ctx);
        b.setSmallIcon(android.R.drawable.ic_menu_directions)
                .setContentTitle(title)
                .setContentText(text)
                .setSubText(subText)
                .setCategory(Notification.CATEGORY_NAVIGATION)
                .setOngoing(true)
                .setOnlyAlertOnce(true);
        nm.notify(2001, b.build());
    }
}
