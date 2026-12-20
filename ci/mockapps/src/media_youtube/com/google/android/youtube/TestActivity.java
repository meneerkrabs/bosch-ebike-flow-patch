package com.google.android.youtube;

import android.app.Activity;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.widget.TextView;

/** Launcher activity: starts the mediaPlayback foreground service (foreground start is allowed). */
public class TestActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Intent i = getIntent();
        String title = i != null ? i.getStringExtra("title") : null;
        String artist = i != null ? i.getStringExtra("artist") : null;
        if (title == null) title = "YouTube Test Video";
        if (artist == null) artist = "Mock YouTube";
        TextView tv = new TextView(this);
        tv.setText("Mock YouTube\n" + title + "\n" + artist);
        setContentView(tv);
        Intent si = new Intent(this, MediaTestService.class);
        si.putExtra("title", title);
        si.putExtra("artist", artist);
        if (Build.VERSION.SDK_INT >= 26) {
            startForegroundService(si);
        } else {
            startService(si);
        }
    }
}
