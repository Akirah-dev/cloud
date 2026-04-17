package io.qkonnect.agent.ui.history

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import io.qkonnect.agent.data.api.CallDto

@Composable
fun CallHistoryScreen(viewModel: CallHistoryViewModel = hiltViewModel()) {
    val calls by viewModel.calls.collectAsState()
    val loading by viewModel.loading.collectAsState()
    val error by viewModel.error.collectAsState()

    LaunchedEffect(Unit) { viewModel.refresh() }

    Column(modifier = Modifier.fillMaxSize()) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text("Call History", style = MaterialTheme.typography.titleLarge)
            IconButton(onClick = { viewModel.refresh() }, enabled = !loading) {
                Icon(Icons.Default.Refresh, contentDescription = "Refresh")
            }
        }

        if (loading && calls.isEmpty()) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        } else if (error != null && calls.isEmpty()) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text(error!!, color = MaterialTheme.colorScheme.error)
            }
        } else if (calls.isEmpty()) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("No calls yet")
            }
        } else {
            LazyColumn(modifier = Modifier.fillMaxSize()) {
                items(calls, key = { it.id }) { call ->
                    CallItem(call = call, onPlayRecording = { viewModel.playRecording(it) })
                    HorizontalDivider()
                }
            }
        }
    }
}

@Composable
private fun CallItem(call: CallDto, onPlayRecording: (String) -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { }
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = call.destination_number ?: call.caller_number ?: "Unknown",
                style = MaterialTheme.typography.bodyLarge,
            )
            Text(
                text = buildString {
                    call.call_action?.let { append(it.replaceFirstChar { c -> c.uppercaseChar() }) }
                    call.total_duration_seconds?.let {
                        if (isNotEmpty()) append(" - ")
                        val m = it / 60
                        val s = it % 60
                        append("${m}m ${s}s")
                    }
                    if (isEmpty()) append("Pending")
                },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Text(
                text = call.created_at.take(19).replace("T", " "),
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.outline,
            )
        }

        if (call.recording_url != null) {
            IconButton(onClick = { onPlayRecording(call.recording_url) }) {
                Icon(Icons.Default.PlayArrow, contentDescription = "Play recording")
            }
        }
    }
}
