package local.aoi.teacher;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Calendar;
import java.util.TimeZone;

/**
 * Home-screen widget for Read First: today's story line, the same one the app shows (one story a
 * day, a new line every hour from 8:00, read from assets/www/reading/daily.json). Tapping it opens
 * the app on the Read First page, where Aoi reads the line out loud and takes it apart.
 */
public class ReadWidget extends AppWidgetProvider {
    static final int START_HOUR = 8;

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) mgr.updateAppWidget(id, build(ctx));
        scheduleNextHour(ctx);
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        super.onReceive(ctx, intent);
        if ("local.aoi.teacher.READ_TICK".equals(intent.getAction())) {
            AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
            int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, ReadWidget.class));
            onUpdate(ctx, mgr, ids);
        }
    }

    static RemoteViews build(Context ctx) {
        RemoteViews rv = new RemoteViews(ctx.getPackageName(), R.layout.widget_read);
        try {
            JSONArray stories = new JSONObject(readAsset(ctx, "www/reading/daily.json")).getJSONArray("stories");
            Calendar now = Calendar.getInstance();
            Calendar day = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
            day.clear();
            day.set(now.get(Calendar.YEAR), now.get(Calendar.MONTH), now.get(Calendar.DAY_OF_MONTH));
            Calendar epoch = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
            epoch.clear();
            epoch.set(2026, Calendar.JANUARY, 1);
            long d = Math.floorDiv(day.getTimeInMillis() - epoch.getTimeInMillis(), 86400000L);
            int n = stories.length();
            JSONObject story = stories.getJSONObject((int) (((d % n) + n) % n));
            JSONArray lines = story.getJSONArray("lines");
            int shown = Math.min(lines.length(), 1 + Math.max(0, now.get(Calendar.HOUR_OF_DAY) - START_HOUR));
            JSONObject line = lines.getJSONObject(shown - 1);
            rv.setTextViewText(R.id.rw_label, "Aoi · Read First · " + story.getString("title"));
            rv.setTextViewText(R.id.rw_jp, line.getString("jp"));
            rv.setTextViewText(R.id.rw_ro, line.getString("ro"));
            rv.setTextViewText(R.id.rw_foot, "Line " + shown + " of " + lines.length() + " · tap to hear Aoi");
        } catch (Exception e) {
            rv.setTextViewText(R.id.rw_jp, "Aoi Teacher");
        }
        Intent open = new Intent(ctx, MainActivity.class);
        open.putExtra("aoi_open", "read");
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        rv.setOnClickPendingIntent(R.id.rw_root, PendingIntent.getActivity(ctx, 1, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        return rv;
    }

    /** Wake again just after the next hour so a new line appears on time (inexact, battery friendly). */
    static void scheduleNextHour(Context ctx) {
        Calendar next = Calendar.getInstance();
        next.add(Calendar.HOUR_OF_DAY, 1);
        next.set(Calendar.MINUTE, 0);
        next.set(Calendar.SECOND, 30);
        Intent tick = new Intent(ctx, ReadWidget.class).setAction("local.aoi.teacher.READ_TICK");
        PendingIntent pi = PendingIntent.getBroadcast(ctx, 2, tick, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.set(AlarmManager.RTC, next.getTimeInMillis(), pi);
    }

    static String readAsset(Context ctx, String path) throws Exception {
        try (InputStream in = ctx.getAssets().open(path)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int k;
            while ((k = in.read(buf)) > 0) out.write(buf, 0, k);
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        }
    }
}
