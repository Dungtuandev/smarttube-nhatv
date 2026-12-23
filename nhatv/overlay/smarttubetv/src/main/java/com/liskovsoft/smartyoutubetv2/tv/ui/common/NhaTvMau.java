package com.liskovsoft.smartyoutubetv2.tv.ui.common;

import android.app.Activity;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.util.LruCache;

import androidx.annotation.NonNull;
import androidx.leanback.app.BackgroundManager;

import com.bumptech.glide.Glide;
import com.bumptech.glide.request.target.CustomTarget;
import com.bumptech.glide.request.transition.Transition;

/**
 * Giao diện Nhà TV: nền "đổ màu" theo ảnh video đang chọn (kiểu Google TV) và nền kính mờ cho thanh bên.
 * Nền được vẽ 1 lần vào ảnh nhỏ (1/6 màn hình) rồi BackgroundManager phóng to + chuyển mượt → nhẹ cho box yếu.
 */
public final class NhaTvMau {
    private static final int NEN = 0xFF0A0B12;          // màu nền tối
    private static final int MAU_MAC_DINH = 0xFF4C5BD4; // khi chưa có màu
    private static final long TRE_MS = 220;            // chờ dừng lướt rồi mới đổi (đỡ giật)
    private static final LruCache<String, Integer> DEM = new LruCache<>(200);
    private static final Handler H = new Handler(Looper.getMainLooper());
    private static Runnable sViec;
    private static int sMauHienTai;

    private NhaTvMau() { }

    /** Nền mặc định: tối + 2 đốm màu dịu. */
    public static Drawable nenGoc(Activity a) {
        return veNen(a, MAU_MAC_DINH, 0.55f);
    }

    /** Glass panel cho thanh bên. */
    public static Drawable nenThanhBen(Resources r) {
        float dp = r.getDisplayMetrics().density;
        GradientDrawable g = new GradientDrawable();
        g.setColor(0xB3121420);
        g.setCornerRadii(new float[]{0, 0, 28 * dp, 28 * dp, 28 * dp, 28 * dp, 0, 0});
        g.setStroke(Math.max(1, Math.round(dp)), 0x1FFFFFFF);
        return g;
    }

    /** Gọi khi chọn 1 video: lấy màu chủ đạo của ảnh rồi đổ màu nền (chuyển mượt). */
    public static void doiTheoAnh(final Activity a, final BackgroundManager bm, final String url) {
        if (a == null || bm == null || url == null) return;
        if (sViec != null) H.removeCallbacks(sViec);
        sViec = () -> {
            Integer daCo = DEM.get(url);
            if (daCo != null) {
                apMau(a, bm, daCo);
                return;
            }
            try {
                Glide.with(a).asBitmap().load(url).override(48, 27).into(new CustomTarget<Bitmap>(48, 27) {
                    @Override
                    public void onResourceReady(@NonNull Bitmap b, Transition<? super Bitmap> t) {
                        int mau = mauChuDao(b);
                        DEM.put(url, mau);
                        apMau(a, bm, mau);
                    }

                    @Override
                    public void onLoadCleared(Drawable d) { }
                });
            } catch (Throwable ignored) {
            }
        };
        H.postDelayed(sViec, TRE_MS);
    }

    private static void apMau(Activity a, BackgroundManager bm, int mau) {
        if (a.isFinishing() || !bm.isAttached()) return;
        if (mau == sMauHienTai) return;
        sMauHienTai = mau;
        try {
            bm.setDrawable(veNen(a, mau, 0.75f));
        } catch (Throwable ignored) {
        }
    }

    /** Màu chủ đạo: trung bình các điểm đủ đậm/đủ sáng (theo vòng màu), tăng bão hòa nhẹ. */
    static int mauChuDao(Bitmap b) {
        float[] hsv = new float[3];
        double x = 0, y = 0, tong = 0, s = 0, v = 0;
        for (int py = 0; py < b.getHeight(); py += 1)
            for (int px = 0; px < b.getWidth(); px += 1) {
                int p = b.getPixel(px, py);
                Color.colorToHSV(p, hsv);
                if (hsv[2] < 0.18f) continue;
                double w = hsv[1] * hsv[1] * hsv[2] + 0.02;
                x += Math.cos(Math.toRadians(hsv[0])) * w;
                y += Math.sin(Math.toRadians(hsv[0])) * w;
                s += hsv[1] * w;
                v += hsv[2] * w;
                tong += w;
            }
        if (tong < 1e-3) return MAU_MAC_DINH;
        float h = (float) Math.toDegrees(Math.atan2(y, x));
        if (h < 0) h += 360;
        float sat = (float) Math.min(0.95, Math.max(0.55, s / tong + 0.25));
        float val = (float) Math.min(1.0, Math.max(0.7, v / tong + 0.1));
        return Color.HSVToColor(new float[]{h, sat, val});
    }

    /** Vẽ nền vào ảnh nhỏ: màu tối + đốm màu lớn góc phải trên + đốm phụ, mờ dần sang trái/dưới. */
    static Drawable veNen(Activity a, int mau, float doDam) {
        int w = Math.max(160, a.getResources().getDisplayMetrics().widthPixels / 6);
        int h = Math.max(90, a.getResources().getDisplayMetrics().heightPixels / 6);
        Bitmap bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(bmp);
        c.drawColor(NEN);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.DITHER_FLAG);
        int m = mau & 0x00FFFFFF;
        int a1 = Math.round(255 * doDam);
        p.setShader(new RadialGradient(w * 0.78f, h * 0.12f, h * 1.15f,
                new int[]{(a1 << 24) | m, ((a1 / 3) << 24) | m, m},
                new float[]{0f, 0.5f, 1f}, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, w, h, p);
        int phu = phaMau(mau);
        p.setShader(new RadialGradient(w * 0.15f, h * 1.05f, h * 0.9f,
                new int[]{0x40000000 | (phu & 0xFFFFFF), phu & 0xFFFFFF},
                null, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, w, h, p);
        // làm tối bên trái để chữ / thanh bên dễ đọc
        p.setShader(new android.graphics.LinearGradient(0, 0, w * 0.55f, 0,
                0x99000000, 0x00000000, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, w, h, p);
        BitmapDrawable d = new BitmapDrawable(a.getResources(), bmp);
        d.setFilterBitmap(true);
        d.setDither(true);
        return d;
    }

    /** Màu phụ: xoay vòng màu 40° cho nền có chiều sâu. */
    private static int phaMau(int mau) {
        float[] hsv = new float[3];
        Color.colorToHSV(mau, hsv);
        hsv[0] = (hsv[0] + 40) % 360;
        hsv[2] = Math.min(1f, hsv[2] * 0.8f);
        return Color.HSVToColor(hsv);
    }
}
