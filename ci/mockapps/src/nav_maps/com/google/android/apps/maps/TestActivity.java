package com.google.android.apps.maps;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.widget.TextView;

/** Launcher activity: posts the same nav notification on start (am start path). */
public class TestActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Intent i = getIntent();
        String title = i != null ? i.getStringExtra("title") : null;
        String text = i != null ? i.getStringExtra("text") : null;
        String subText = i != null ? i.getStringExtra("subText") : null;
        TextView tv = new TextView(this);
        tv.setText("Mock Google Maps\n" + (title != null ? title : "Over 120 m") + "\n"
                + (text != null ? text : "Sla rechtsaf") + "\n" + (subText != null ? subText : "Dorpsstraat"));
        setContentView(tv);
        TestReceiver.post(this, title, text, subText);
    }
}
