// SPDX-License-Identifier: Apache-2.0
import android.graphics.Rect
import android.graphics.RectF
import com.android.launcher3.smartisan.config.*
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory
import org.w3c.dom.Element

private fun readValues(file: File): Map<String, String> {
    val parser = DocumentBuilderFactory.newInstance().apply {
        setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)
        isXIncludeAware = false
    }.newDocumentBuilder()
    val nodes = parser.parse(file).documentElement.childNodes
    return (0 until nodes.length).mapNotNull { nodes.item(it) as? Element }
        .associate { it.getAttribute("name") to it.textContent.trim() }
}

private fun checkGrid(assets: File, env: SmartisanWindowEnvironment) {
    val profile = checkNotNull(SmartisanLayoutSelector.select(env))
    val dir = File(assets, profile.qualifier)
    val count = profile.mode.resourceCellCount
    val values = readValues(File(dir, "global.xml")) + readValues(File(dir, "MODE_$count/layout.xml"))
    val layout = SmartisanLayoutConfig(profile.qualifier, profile.mode, values)
    val w = env.widthPx
    val h = env.heightPx
    val safe = env.systemInsets
    val dockCount = layout.int("dock_app_count")
    val geom = SmartisanLayoutGeometry.create(
        layout, RectF(0f, 0f, w.toFloat(), h.toFloat()), dockCount, safe, densityDpi = env.densityDpi
    )
    check(geom.columns == env.columns && geom.rows == env.rows)
    check(geom.cells.size == count && count == env.columns * env.rows)
    check(geom.iconSize > 0f && dockCount > 0)
    val grid = geom.cells.indices.map { checkNotNull(geom.cellRect(it)) }
    val dock = (0 until dockCount).map { checkNotNull(geom.dockRect(it, dockCount)) }
    val slots = grid + dock
    for ((i, a) in slots.withIndex()) {
        check(a.left < a.right && a.top < a.bottom)
        check(a.left >= safe.left && a.right <= w - safe.right)
        check(a.top >= safe.top && a.bottom <= h - safe.bottom)
        for (b in slots.drop(i + 1)) {
            check(a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top) {
                "Overlap: $a and $b"
            }
        }
    }
    println("PASS ${w}x$h @${env.densityDpi}dpi ${env.columns}x${env.rows} insets=$safe cells=$count dock=$dockCount")
}

fun main(args: Array<String>) {
    val env = SmartisanWindowEnvironment(1440, 3200, 560, 1f, 0, true, false, 4, 5)
    for (shape in listOf(env, env.copy(columns = 3, rows = 4))) {
        // The nuwa overlay defines a 117px status bar and 122px cutout rectangle.
        // The bottom insets and stress case are synthetic, not hardware measurements.
        val cases = listOf(
            Rect(), Rect(0, 117, 0, 84), Rect(0, 122, 0, 84), Rect(0, 144, 0, 168)
        )
        for (insets in cases) {
            checkGrid(File(args.single()), shape.copy(systemInsets = insets))
        }
    }
    val unsupported = listOf(
        env.copy(columns = 3, rows = 3), env.copy(columns = 5),
        env.copy(isMultiDisplay = true), env.copy(smallestWidthDp = 600)
    )
    for (case in unsupported) check(SmartisanLayoutSelector.select(case) == null)
    println("PASS fallback: 3x3, 5x5, multiple displays, 600dp")
}
