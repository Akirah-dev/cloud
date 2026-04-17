package io.qkonnect.agent.ui.login

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import io.qkonnect.agent.data.repo.AgentRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class LoginViewModel @Inject constructor(
    private val repo: AgentRepository,
) : ViewModel() {

    private val _loggedIn = MutableStateFlow(repo.isLoggedIn())
    val loggedIn: StateFlow<Boolean> = _loggedIn

    private val _isAdmin = MutableStateFlow(repo.isAdmin())
    val isAdmin: StateFlow<Boolean> = _isAdmin

    private val _error = MutableStateFlow<String?>(null)
    val error: StateFlow<String?> = _error

    private val _loading = MutableStateFlow(false)
    val loading: StateFlow<Boolean> = _loading

    fun login(name: String, pin: String) {
        if (name.isBlank() || pin.isBlank()) {
            _error.value = "Name and PIN are required"
            return
        }
        viewModelScope.launch {
            _loading.value = true
            _error.value = null
            try {
                repo.login(name, pin)
                _isAdmin.value = repo.isAdmin()
                _loggedIn.value = true
            } catch (e: Exception) {
                _error.value = "Login failed: ${e.localizedMessage ?: "Unknown error"}"
            } finally {
                _loading.value = false
            }
        }
    }

    fun logout() {
        repo.logout()
        _loggedIn.value = false
        _isAdmin.value = false
    }
}
