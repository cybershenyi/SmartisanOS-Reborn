// SPDX-License-Identifier: Apache-2.0
// JVM-only value types used by the four upstream layout files. Never package in an APK.
package android.graphics

data class PointF(val x: Float, val y: Float)

data class Rect(val left: Int = 0, val top: Int = 0, val right: Int = 0, val bottom: Int = 0)

data class RectF(val left: Float, val top: Float, val right: Float, val bottom: Float) {
    fun width() = right - left
    fun height() = bottom - top
    fun centerX() = (left + right) / 2f
    fun centerY() = (top + bottom) / 2f
}
