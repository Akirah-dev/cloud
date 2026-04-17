package io.qkonnect.agent.ui.history

import android.content.Intent
import android.net.Uri
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import android.content.Context
import io.qkonnect.agent.data.api.CallDto
import io.qkonnect.agent.data.repo.AgentRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class CallHistoryViewModel @Inject constructor(
    private val repo: AgentRepository,
    @ApplicationContext private val context: Context,
) : ViewModel() {

    private val _calls = MutableStateFlow<List<CallDto>>(emptyList())
    val calls: StateFlow<List<CallDto>> = _calls

    private val _loading = MutableStateFlow(false)
    val loading: StateFlow<Boolean> = _loading

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error

    fun refresh() {
        viewModelScope.launch {
            _loading.value = true
            _error.value = null
            try {
                _calls.value = repo.getCalls()
            } catch (e: Exception) {
                _error.value = e.localizedMessage ?: "Failed to load calls"
            } finally {
                _loading.value = false
            }
        }
    }

    fun playRecording(url: String) {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK
        }
        context.startActivity(intent)
    }
}
