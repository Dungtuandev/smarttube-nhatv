package com.liskovsoft.smartyoutubetv2.common.nhatv;

import android.app.Activity;
import android.app.Application;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;

import com.liskovsoft.smartyoutubetv2.common.prefs.PlayerData;
import com.liskovsoft.smartyoutubetv2.common.prefs.PlayerTweaksData;
import com.liskovsoft.youtubeapi.service.internal.MediaServiceData;

/**
 * Nhà TV: cài đặt gọn mặc định (áp 1 lần cho mỗi phiên bản cài đặt, sau đó người dùng vẫn tự đổi được trong Cài đặt).
 * - Trình phát: chỉ giữ nút hay dùng (phát/dừng, trước/sau, tốc độ, chất lượng, kênh, thích/không thích, phụ đề);
 *   bỏ dòng thông số "1080/30/VP9", đồng hồ + ngày, "Còn lại".
 * - Trang chủ: ẩn video đã xem và danh sách phát kết hợp → toàn video mới.
 * - Tắt SponsorBlock (các đoạn xanh/vàng trên thanh tua bị tự bỏ qua) → video phát liền mạch.
 * Chạy khi màn hình đầu tiên hiện ra (lúc đó app đã khởi tạo xong dữ liệu).
 */
public final class NhaTvCaiDat {
    private static final String KHOA = "cai_dat_gon_v1";
    private static final String KHOA_SB = "tat_sponsor_v1";

    private NhaTvCaiDat() { }

    public static void dangKy(final Application app) {
        final SharedPreferences sp = app.getSharedPreferences("nhatv", Context.MODE_PRIVATE);
        if (sp.getBoolean(KHOA, false) && sp.getBoolean(KHOA_SB, false)) return;
        app.registerActivityLifecycleCallbacks(new Theo(app, sp));
    }

    private static final class Theo implements Application.ActivityLifecycleCallbacks {
        private final Application app;
        private final SharedPreferences sp;
        private boolean xong;

        Theo(Application app, SharedPreferences sp) {
            this.app = app;
            this.sp = sp;
        }

        @Override
        public void onActivityResumed(Activity a) {
            if (xong) return;
            xong = true;
            new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                @Override
                public void run() {
                    if (!sp.getBoolean(KHOA, false)) ap(app);
                    if (!sp.getBoolean(KHOA_SB, false)) tatSponsorBlock(app);
                    sp.edit().putBoolean(KHOA, true).putBoolean(KHOA_SB, true).apply();
                    app.unregisterActivityLifecycleCallbacks(Theo.this);
                }
            }, 1500);
        }

        @Override public void onActivityCreated(Activity a, Bundle b) { }
        @Override public void onActivityStarted(Activity a) { }
        @Override public void onActivityPaused(Activity a) { }
        @Override public void onActivityStopped(Activity a) { }
        @Override public void onActivitySaveInstanceState(Activity a, Bundle b) { }
        @Override public void onActivityDestroyed(Activity a) { }
    }

    static void tatSponsorBlock(Context c) {
        try {
            com.liskovsoft.smartyoutubetv2.common.prefs.SponsorBlockData.instance(c).setSponsorBlockEnabled(false);
        } catch (Throwable ignored) {
        }
    }

    static void ap(Context c) {
        try {
            PlayerTweaksData t = PlayerTweaksData.instance(c);
            t.setPlayerButtonDisabled(PlayerTweaksData.PLAYER_BUTTON_REPEAT_MODE | PlayerTweaksData.PLAYER_BUTTON_PIP
                    | PlayerTweaksData.PLAYER_BUTTON_SCREEN_DIMMING | PlayerTweaksData.PLAYER_BUTTON_CHAT
                    | PlayerTweaksData.PLAYER_BUTTON_SEARCH | PlayerTweaksData.PLAYER_BUTTON_VIDEO_STATS
                    | PlayerTweaksData.PLAYER_BUTTON_VIDEO_INFO | PlayerTweaksData.PLAYER_BUTTON_SUBSCRIBE
                    | PlayerTweaksData.PLAYER_BUTTON_ADD_TO_PLAYLIST);
            t.setPlayerButtonEnabled(PlayerTweaksData.PLAYER_BUTTON_PLAY_PAUSE | PlayerTweaksData.PLAYER_BUTTON_PREVIOUS
                    | PlayerTweaksData.PLAYER_BUTTON_NEXT | PlayerTweaksData.PLAYER_BUTTON_VIDEO_SPEED
                    | PlayerTweaksData.PLAYER_BUTTON_HIGH_QUALITY | PlayerTweaksData.PLAYER_BUTTON_OPEN_CHANNEL
                    | PlayerTweaksData.PLAYER_BUTTON_LIKE | PlayerTweaksData.PLAYER_BUTTON_DISLIKE
                    | PlayerTweaksData.PLAYER_BUTTON_SUBTITLES);
        } catch (Throwable ignored) {
        }
        try {
            PlayerData p = PlayerData.instance(c);
            p.setQualityInfoEnabled(false);
            p.setClockEnabled(false);
            p.setRemainingTimeEnabled(false);
            p.setEndingTimeEnabled(false);
        } catch (Throwable ignored) {
        }
        try {
            MediaServiceData m = MediaServiceData.instance();
            m.setContentHidden(MediaServiceData.CONTENT_WATCHED_HOME, true);
            m.setContentHidden(MediaServiceData.CONTENT_MIXES, true);
        } catch (Throwable ignored) {
        }
    }
}
