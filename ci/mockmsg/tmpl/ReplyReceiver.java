package __PKG__;

import android.app.RemoteInput;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import android.widget.Toast;

/** Receives the RemoteInput reply sent through the notification reply PendingIntent. */
public final class ReplyReceiver extends BroadcastReceiver {
    public static final String TAG = "__TAG__";

    @Override
    public void onReceive(Context context, Intent intent) {
        try {
            String text = "";
            if (intent != null) {
                Bundle results = RemoteInput.getResultsFromIntent(intent);
                if (results != null) {
                    CharSequence cs = results.getCharSequence("reply");
                    if (cs != null) text = cs.toString();
                }
                if (text.isEmpty() && intent.hasExtra("reply")) {
                    CharSequence cs = intent.getCharSequenceExtra("reply");
                    if (cs != null) text = cs.toString();
                }
            }
            Log.i(TAG, "REPLY GOT " + text);
            Toast.makeText(context, TAG + " REPLY GOT " + text, Toast.LENGTH_LONG).show();
        } catch (Throwable t) {
            Log.e(TAG, "REPLY ERROR " + t, t);
        }
    }
}
