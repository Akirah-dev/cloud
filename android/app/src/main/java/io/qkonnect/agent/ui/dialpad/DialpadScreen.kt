package io.qkonnect.agent.ui.dialpad

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Backspace
import androidx.compose.material.icons.filled.Call
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel

@Composable
fun DialpadScreen(viewModel: DialpadViewModel = hiltViewModel()) {
    val number by viewModel.number.collectAsState()
    val status by viewModel.status.collectAsState()
    val loading by viewModel.calling.collectAsState()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        // Number display
        Text(
            text = number.ifBlank { "Enter number" },
            style = MaterialTheme.typography.headlineLarge.copy(fontSize = 32.sp),
            modifier = Modifier.padding(vertical = 24.dp),
            maxLines = 1,
        )

        // Status message
        if (status != null) {
            Text(
                text = status!!,
                color = if (status!!.startsWith("Error")) MaterialTheme.colorScheme.error
                else MaterialTheme.colorScheme.primary,
                modifier = Modifier.padding(bottom = 8.dp),
            )
        }

        // Dialpad grid
        val keys = listOf("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")
        for (row in keys.chunked(3)) {
            Row(
                modifier = Modifier.padding(vertical = 4.dp),
                horizontalArrangement = Arrangement.spacedBy(16.dp),
            ) {
                for (key in row) {
                    FilledTonalButton(
                        onClick = { viewModel.appendDigit(key) },
                        modifier = Modifier.size(72.dp),
                        shape = CircleShape,
                    ) {
                        Text(key, fontSize = 24.sp)
                    }
                }
            }
        }

        Spacer(Modifier.height(16.dp))

        // Call + backspace row
        Row(
            horizontalArrangement = Arrangement.spacedBy(24.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            // Backspace
            IconButton(onClick = { viewModel.backspace() }) {
                Icon(Icons.Default.Backspace, contentDescription = "Backspace")
            }

            // Call button
            FloatingActionButton(
                onClick = { viewModel.placeCall() },
                containerColor = MaterialTheme.colorScheme.primary,
            ) {
                if (loading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        color = MaterialTheme.colorScheme.onPrimary,
                        strokeWidth = 2.dp,
                    )
                } else {
                    Icon(
                        Icons.Default.Call,
                        contentDescription = "Call",
                        tint = MaterialTheme.colorScheme.onPrimary,
                    )
                }
            }

            // Clear
            TextButton(onClick = { viewModel.clear() }) {
                Text("Clear")
            }
        }
    }
}
