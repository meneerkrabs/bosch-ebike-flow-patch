package com.google.android.youtube;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.media.MediaMetadata;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.os.Build;
import android.os.IBinder;
import android.os.SystemClock;

/**
 * Holds an active MediaSession (metadata Blinding Lights / The Weeknd, STATE_PLAYING)
 * and runs as a mediaPlayback foreground service with a MediaStyle notification
 * carrying the session token, so MediaSessionManager.getActiveSessions(listenerComponent)
 * and NotificationListenerService both see the mock Spotify playback.
 */
public class MediaTestService extends Service {
    static final String CHANNEL = "mock_media";
    static final int NOTIF_ID = 3001;

    private MediaSession mSession;

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String title = intent != null ? intent.getStringExtra("title") : null;
        String artist = intent != null ? intent.getStringExtra("artist") : null;
        if (title == null) title = "YouTube Test Video";
        if (artist == null) artist = "Mock YouTube";

        ensureChannel();
        if (mSession == null) {
            mSession = new MediaSession(this, "MockMedia");
            mSession.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS
                    | MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);
            mSession.setCallback(new MediaSession.Callback() {
                @Override
                public void onPlay() {
                    setState(PlaybackState.STATE_PLAYING);
                }

                @Override
                public void onPause() {
                    setState(PlaybackState.STATE_PAUSED);
                }

                @Override
                public void onStop() {
                    setState(PlaybackState.STATE_STOPPED);
                }
            });
        }
        mSession.setMetadata(new MediaMetadata.Builder()
                .putString(MediaMetadata.METADATA_KEY_TITLE, title)
                .putString(MediaMetadata.METADATA_KEY_ARTIST, artist)
                .putString(MediaMetadata.METADATA_KEY_ALBUM, "Mock Album")
                .putLong(MediaMetadata.METADATA_KEY_DURATION, 200000L)
                .build());
        setState(PlaybackState.STATE_PLAYING);
        mSession.setActive(true);

        Notification n = buildNotification(title, artist);
        startForeground(NOTIF_ID, n);
        return START_STICKY;
    }

    private void setState(int state) {
        if (mSession == null) return;
        mSession.setPlaybackState(new PlaybackState.Builder()
                .setActions(PlaybackState.ACTION_PLAY
                        | PlaybackState.ACTION_PAUSE
                        | PlaybackState.ACTION_PLAY_PAUSE
                        | PlaybackState.ACTION_SKIP_TO_NEXT
                        | PlaybackState.ACTION_SKIP_TO_PREVIOUS
                        | PlaybackState.ACTION_STOP)
                .setState(state, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1.0f,
                        SystemClock.elapsedRealtime())
                .build());
    }

    private void ensureChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            NotificationChannel ch = new NotificationChannel(
                    CHANNEL, "Mock media", NotificationManager.IMPORTANCE_LOW);
            nm.createNotificationChannel(ch);
        }
    }

    private Notification buildNotification(String title, String artist) {
        Notification.Builder b = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(this, CHANNEL)
                : new Notification.Builder(this);
        b.setSmallIcon(android.R.drawable.ic_media_play)
                .setContentTitle(title)
                .setContentText(artist)
                .setCategory(Notification.CATEGORY_TRANSPORT)
                .setOngoing(true)
                .setOnlyAlertOnce(true);
        if (mSession != null) {
            b.setStyle(new Notification.MediaStyle()
                    .setMediaSession(mSession.getSessionToken())
                    .setShowActionsInCompactView(0));
        }
        return b.build();
    }

    @Override
    public void onDestroy() {
        try {
            if (mSession != null) {
                mSession.setActive(false);
                mSession.release();
                mSession = null;
            }
        } catch (Throwable ignored) {
        }
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
