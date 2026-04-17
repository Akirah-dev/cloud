package io.qkonnect.agent.data.api

import retrofit2.http.*

/** DTOs matching the backend's Pydantic schemas. */

data class LoginRequest(val name: String, val pin: String)

data class AgentDto(
    val id: Int,
    val name: String,
    val extension: String?,
    val mobile: String?,
    val did: String?,
    val is_admin: Boolean,
    val is_active: Boolean,
    val created_at: String,
)

data class TokenResponse(
    val access_token: String,
    val token_type: String,
    val expires_in: Int,
    val agent: AgentDto,
)

data class PlaceCallRequest(
    val customer_number: String,
    val call_priority: Int = 2,
)

data class PlaceCallResponse(
    val ok: Boolean,
    val qkonnect_response: String?,
    val request_url: String?,
)

data class CallDto(
    val id: Int,
    val call_id: String?,
    val agent_id: Int?,
    val agent_number: String?,
    val agent_name: String?,
    val caller_number: String?,
    val destination_number: String?,
    val virtual_number: String?,
    val call_start_time: String?,
    val call_end_time: String?,
    val total_duration_seconds: Int?,
    val call_action: String?,
    val recording_url: String?,
    val created_at: String,
)

data class AgentCreateRequest(
    val name: String,
    val pin: String,
    val extension: String?,
    val mobile: String?,
    val did: String?,
    val is_admin: Boolean = false,
)

interface ApiService {

    // --- Auth ---

    @POST("auth/login")
    suspend fun login(@Body body: LoginRequest): TokenResponse

    @GET("auth/me")
    suspend fun me(): AgentDto

    // --- Calls ---

    @POST("calls")
    suspend fun placeCall(@Body body: PlaceCallRequest): PlaceCallResponse

    @GET("calls")
    suspend fun getCalls(
        @Query("limit") limit: Int = 50,
        @Query("all_agents") allAgents: Boolean = false,
    ): List<CallDto>

    // --- Agents (admin) ---

    @GET("agents")
    suspend fun listAgents(): List<AgentDto>

    @POST("agents")
    suspend fun createAgent(@Body body: AgentCreateRequest): AgentDto

    @DELETE("agents/{id}")
    suspend fun deleteAgent(@Path("id") id: Int)
}
