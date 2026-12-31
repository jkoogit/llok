package com.moabona.llok

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.moabona.llok.ui.screens.HomeScreen
import com.moabona.llok.ui.theme.LlokTheme

/**
 * 실록셀록 메인 Activity — Compose Material 3 스캐폴드 진입점.
 */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            LlokTheme {
                HomeScreen()
            }
        }
    }
}
