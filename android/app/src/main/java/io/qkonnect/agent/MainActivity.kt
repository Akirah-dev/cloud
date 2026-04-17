package io.qkonnect.agent

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import dagger.hilt.android.AndroidEntryPoint
import io.qkonnect.agent.ui.nav.AppNavGraph
import io.qkonnect.agent.ui.theme.QkonnectTheme

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            QkonnectTheme {
                AppNavGraph()
            }
        }
    }
}
