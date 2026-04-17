package io.qkonnect.agent.ui.admin

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import io.qkonnect.agent.data.api.AgentDto
import io.qkonnect.agent.data.repo.AgentRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class AdminViewModel @Inject constructor(
    private val repo: AgentRepository,
) : ViewModel() {

    private val _agents = MutableStateFlow<List<AgentDto>>(emptyList())
    val agents: StateFlow<List<AgentDto>> = _agents

    private val _loading = MutableStateFlow(false)
    val loading: StateFlow<Boolean> = _loading

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error

    fun refresh() {
        viewModelScope.launch {
            _loading.value = true
            _error.value = null
            try {
                _agents.value = repo.listAgents()
            } catch (e: Exception) {
                _error.value = e.localizedMessage ?: "Failed to load agents"
            } finally {
                _loading.value = false
            }
        }
    }

    fun createAgent(
        name: String,
        pin: String,
        extension: String?,
        mobile: String?,
        did: String?,
    ) {
        viewModelScope.launch {
            _error.value = null
            try {
                repo.createAgent(name, pin, extension, mobile, did)
                refresh()
            } catch (e: Exception) {
                _error.value = e.localizedMessage ?: "Failed to create agent"
            }
        }
    }

    fun deleteAgent(id: Int) {
        viewModelScope.launch {
            try {
                repo.deleteAgent(id)
                _agents.value = _agents.value.filter { it.id != id }
            } catch (e: Exception) {
                _error.value = e.localizedMessage ?: "Failed to delete agent"
            }
        }
    }
}
