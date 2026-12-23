package com.liskovsoft.smartyoutubetv2.tv.ui.common;

import android.content.Context;
import android.content.res.AssetManager;
import android.graphics.Typeface;
import android.graphics.fonts.Font;
import android.graphics.fonts.FontFamily;
import android.os.Build;

import java.lang.reflect.Field;
import java.util.HashMap;
import java.util.Map;

/**
 * Giao diện Nhà TV: thay phông mặc định của cả app bằng "Be Vietnam Pro" (SIL OFL 1.1, thiết kế cho tiếng Việt,
 * dáng hiện đại gần với phông giao diện YouTube). Chữ/ký tự phông không có (emoji, chữ Hán…) vẫn lấy từ phông hệ thống.
 * Lỗi gì cũng bỏ qua → app vẫn chạy với phông gốc.
 */
public final class NhaTvFont {
    private NhaTvFont() { }

    public static void ap(Context c) {
        if (Build.VERSION.SDK_INT < 29) return; // cần Typeface.CustomFallbackBuilder (Android 10+)
        try {
            AssetManager a = c.getAssets();
            FontFamily ho = new FontFamily.Builder(font(a, "Regular", 400))
                    .addFont(font(a, "Light", 300))
                    .addFont(font(a, "Medium", 500))
                    .addFont(font(a, "SemiBold", 600))
                    .addFont(font(a, "Bold", 700))
                    .build();
            Typeface goc = new Typeface.CustomFallbackBuilder(ho).setSystemFallback("sans-serif").build();
            Typeface thuong = Typeface.create(goc, 400, false);
            Typeface vua = Typeface.create(goc, 500, false);
            Typeface dam = Typeface.create(goc, 700, false);
            Typeface nhe = Typeface.create(goc, 300, false);

            // 1. Bảng tên phông hệ thống (TextView có fontFamily="sans-serif…")
            try {
                Field f = Typeface.class.getDeclaredField("sSystemFontMap");
                f.setAccessible(true);
                @SuppressWarnings("unchecked")
                Map<String, Typeface> cu = (Map<String, Typeface>) f.get(null);
                Map<String, Typeface> moi = new HashMap<>(cu);
                moi.put("sans-serif", thuong);
                moi.put("sans-serif-regular", thuong);
                moi.put("sans-serif-condensed", thuong);
                moi.put("sans-serif-medium", vua);
                moi.put("sans-serif-condensed-medium", vua);
                moi.put("sans-serif-light", nhe);
                moi.put("sans-serif-condensed-light", nhe);
                moi.put("sans-serif-black", dam);
                moi.put("roboto", thuong);
                f.set(null, moi);
            } catch (Throwable ignored) {
            }

            // 2. Phông mặc định (TextView không ghi fontFamily)
            datTinh("DEFAULT", thuong);
            datTinh("SANS_SERIF", thuong);
            datTinh("DEFAULT_BOLD", dam);
            datTinh("sDefaultTypeface", thuong);
            try {
                Field f = Typeface.class.getDeclaredField("sDefaults");
                f.setAccessible(true);
                f.set(null, new Typeface[]{thuong, dam, Typeface.create(goc, 400, true), Typeface.create(goc, 700, true)});
            } catch (Throwable ignored) {
            }
        } catch (Throwable ignored) {
        }
    }

    private static Font font(AssetManager a, String ten, int nang) throws Exception {
        return new Font.Builder(a, "fonts/BeVietnamPro-" + ten + ".ttf").setWeight(nang).build();
    }

    private static void datTinh(String ten, Typeface t) {
        try {
            Field f = Typeface.class.getDeclaredField(ten);
            f.setAccessible(true);
            f.set(null, t);
        } catch (Throwable ignored) {
        }
    }
}
