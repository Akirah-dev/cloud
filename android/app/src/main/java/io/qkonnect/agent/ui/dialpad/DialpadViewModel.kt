package io.qkonnect.agent.ui.dialpad

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import io.qkonnect.agent.data.repo.AgentRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class DialpadViewModel @Inject constructor(
    private val repo: AgentRepository,
) : ViewModel() {

    private val _number = MutableStateFlow("")
    val number: StateFlow<String> = _number

    private val _status = MutableStateFlow<String?>(null)
    val status: StateFlow<String?> = _status

    private val _calling = MutableStateFlow(false)
    val calling: StateFlow<Boolean> = _calling

    fun appendDigit(digit: String) {
        if (_number.value.length < 20) {
            _number.value += digit
        }
    }

    fun backspace() {
        _number.value = _number.value.dropLast(1)
    }

    fun clear() {
        _number.value = ""
        _status.value = null
    }

    fun placeCall() {
        val num = _number.value.trim()
        if (num.length < 5) {
            _status.value = "Enter a valid phone number"
            return
        }
        viewModelScope.launch {
            _calling.value = true
            _status.value = null
            try {
                val resp = repo.placeCall(num)
                _status.value = if (resp.ok) "Calling $num..." else "Failed: ${resp.qkonnect_response}"
            } catch (e: Exception) {
                _status.value = "Error: ${e.localizedMessage ?: "Unknown"}"
            } finally {
                _calling.value = false
            }
        }
    }
}
