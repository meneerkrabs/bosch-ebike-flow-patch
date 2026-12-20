package __PKG__;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Person;
import android.app.RemoteInput;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.graphics.drawable.Icon;
import android.os.Build;
import android.util.Log;
import android.widget.Toast;

/** Mock messaging app notification poster (used only for FlowMediaService PoC tests). */
public final class TestReceiver extends BroadcastReceiver {
    public static final String TAG = "__TAG__";
    public static final String CHANNEL_ID = "mock_messages";
    public static final String REPLY_ACTION = "__PKG__.REPLY";
    public static final String REPLY_KEY = "reply";

    @Override
    public void onReceive(Context context, Intent intent) {
        try {
            String sender = intent != null ? intent.getStringExtra("sender") : null;
            if (sender == null || sender.isEmpty()) sender = "Alice";
            String msg = intent != null ? intent.getStringExtra("msg") : null;
            if (msg == null || msg.isEmpty()) msg = "Hallo, ben je er al?";
            post(context, sender, msg);
        } catch (Throwable t) {
            Log.e(TAG, "POST ERROR " + t, t);
        }
    }

    private static void post(Context context, String sender, String msg) {
        NotificationManager nm = (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel ch = new NotificationChannel(CHANNEL_ID, "Messages",
                    NotificationManager.IMPORTANCE_HIGH);
            ch.setDescription("Mock messages");
            nm.createNotificationChannel(ch);
        }

        Person alice = new Person.Builder().setName(sender).setImportant(true).build();

        Intent replyIntent = new Intent(context, ReplyReceiver.class);
        replyIntent.setAction(REPLY_ACTION);
        replyIntent.putExtra("sender", sender);
        PendingIntent replyPi = PendingIntent.getBroadcast(context, 0, replyIntent,
                PendingIntent.FLAG_MUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);

        RemoteInput ri = new RemoteInput.Builder(REPLY_KEY).setLabel("Antwoord").build();
        Notification.Action replyAction = new Notification.Action.Builder(
                Icon.createWithResource(context, android.R.drawable.ic_menu_send),
                "Antwoord", replyPi)
                .addRemoteInput(ri)
                .setAllowGeneratedReplies(true)
                .setSemanticAction(Notification.Action.SEMANTIC_ACTION_REPLY)
                .build();

        Notification.MessagingStyle style = new Notification.MessagingStyle(alice)
                .setConversationTitle(sender)
                .addMessage(msg, System.currentTimeMillis(), alice);

        Notification n = new Notification.Builder(context, CHANNEL_ID)
                .setSmallIcon(android.R.drawable.ic_dialog_email)
                .setContentTitle(sender)
                .setContentText(msg)
                .setStyle(style)
                .setCategory(Notification.CATEGORY_MESSAGE)
                .setShowWhen(true)
                .setAutoCancel(true)
                .addAction(replyAction)
                .build();
        nm.notify(1001, n);
        Log.i(TAG, "NOTIF_POSTED sender=" + sender + " msg=" + msg);
        Toast.makeText(context, TAG + " posted", Toast.LENGTH_SHORT).show();
    }
}
