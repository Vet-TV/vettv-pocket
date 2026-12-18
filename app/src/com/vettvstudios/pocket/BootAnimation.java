// SPDX-License-Identifier: GPL-3.0-or-later

package com.vettvstudios.pocket;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;

/**
 * Boot splash animation for VetTV Pocket (by VetTV Studios), shown while the guest OS starts.
 * Draws the original VetTV Pocket emblem — a crimson rounded studio-pocket badge with a top
 * broadcast bar, geometric white 'V' monogram, and pulsing live signal dot (tools/gen_logo.py).
 *
 * The picture is a pure function of time `t` in seconds and is drawn in its own units:
 * WIDTH wide, centered horizontally at x = 0, with y growing downwards from TOP to BOTTOM.
 */
final class BootAnimation {
    /** Seconds after which the intro settles into its steady breathing idle state. */
    static final float INTRO = 2.6f;
    /** Emblem bounds in animation units. */
    static final float WIDTH = 200, TOP = -100, BOTTOM = 82;

    private static final int CRIMSON = 0xFFE53935;
    private static final int WHITE = 0xFFF5F5F7;

    // Timing in seconds.
    private static final float BADGE_START = 0.0f, BADGE_END = 0.60f;
    private static final float BAR_START = 0.40f, BAR_END = 0.90f;
    private static final float V_START = 0.70f, V_END = 1.35f;
    private static final float DOT_START = 1.25f, DOT_END = 1.75f;
    private static final float PULSE_PERIOD = 2.2f;

    // Geometry (matches tools/gen_logo.py).
    private static final float HALF_W = 92, HALF_H = 82, CORNER = 36;
    private static final float BAR_HALF_W = 36, BAR_TOP = -100, BAR_BOTTOM = -90, BAR_R = 5;
    private static final float DOT_X = 0, DOT_Y = -40, DOT_R = 10.5f;

    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint ring = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path vMonogram = new Path();

    BootAnimation() {
        vMonogram.moveTo(-52, -36);
        vMonogram.lineTo(-27, -36);
        vMonogram.lineTo(0, 18);
        vMonogram.lineTo(27, -36);
        vMonogram.lineTo(52, -36);
        vMonogram.lineTo(11, 48);
        vMonogram.lineTo(-11, 48);
        vMonogram.close();

        ring.setStyle(Paint.Style.STROKE);
        ring.setStrokeWidth(3.5f);
        ring.setColor(WHITE);
    }

    /** Draws the emblem at `t` seconds, its origin at (cx, cy), `unit` pixels per unit. */
    void draw(Canvas c, float cx, float cy, float unit, float t) {
        c.save();
        c.translate(cx, cy);
        c.scale(unit, unit);

        // 1. Crimson studio-pocket badge springs in.
        float badgeU = seg(t, BADGE_START, BADGE_END);
        float badgeScale = lerp(0.82f, 1.0f, backOut(badgeU));
        int badgeAlpha = (int) (255 * cubicOut(badgeU));
        c.save();
        c.scale(badgeScale, badgeScale);
        fill.setColor(CRIMSON);
        fill.setAlpha(badgeAlpha);
        c.drawRoundRect(-HALF_W, -HALF_H, HALF_W, HALF_H, CORNER, CORNER, fill);
        c.restore();

        // 2. Top broadcast accent bar glides down into place.
        if (t >= BAR_START) {
            float barU = seg(t, BAR_START, BAR_END);
            float barOffsetY = lerp(-16f, 0f, cubicOut(barU));
            fill.setColor(CRIMSON);
            fill.setAlpha((int) (255 * smooth(barU)));
            c.drawRoundRect(-BAR_HALF_W, BAR_TOP + barOffsetY, BAR_HALF_W, BAR_BOTTOM + barOffsetY,
                    BAR_R, BAR_R, fill);
        }

        // 3. Geometric white 'V' monogram pops into the center.
        if (t >= V_START) {
            float vU = seg(t, V_START, V_END);
            float vScale = lerp(0.68f, 1.0f, backOut(vU));
            c.save();
            c.scale(vScale, vScale);
            fill.setColor(WHITE);
            fill.setAlpha((int) (255 * smooth(vU)));
            c.drawPath(vMonogram, fill);
            c.restore();
        }

        // 4. Broadcast live dot appears and gently pulses while the guest OS boots.
        if (t >= DOT_START) {
            float dotU = seg(t, DOT_START, DOT_END);
            float breath = t < INTRO ? 0f
                    : 0.5f - 0.5f * (float) Math.cos(TAU * (t - INTRO) / PULSE_PERIOD);
            float dotScale = lerp(0.4f, 1.0f, backOut(dotU)) * (1.0f - 0.08f * breath);
            float dotAlpha = smooth(dotU) * (1.0f - 0.35f * breath);
            fill.setColor(WHITE);
            fill.setAlpha((int) (255 * dotAlpha));
            c.drawCircle(DOT_X, DOT_Y, DOT_R * dotScale, fill);

            if (t >= INTRO) {
                float ripple = ((t - INTRO) % PULSE_PERIOD) / PULSE_PERIOD;
                float ringAlpha = (1.0f - ripple) * 0.45f;
                ring.setAlpha((int) (255 * ringAlpha));
                c.drawCircle(DOT_X, DOT_Y, DOT_R * (1.0f + 1.3f * ripple), ring);
            }
        }

        c.restore();
    }

    // ---- easing ----

    private static final float TAU = (float) (2 * Math.PI);

    private static float lerp(float a, float b, float u) {
        return a + (b - a) * u;
    }

    private static float seg(float t, float from, float to) {
        return Math.max(0f, Math.min(1f, (t - from) / (to - from)));
    }

    private static float smooth(float u) {
        return u * u * (3f - 2f * u);
    }

    private static float cubicOut(float u) {
        float v = 1f - u;
        return 1f - v * v * v;
    }

    private static float backOut(float u) {
        float v = u - 1f;
        return 1f + v * v * (2.7f * v + 1.7f);
    }
}
