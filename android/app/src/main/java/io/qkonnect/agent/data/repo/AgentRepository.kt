package io.qkonnect.agent.data.repo

import io.qkonnect.agent.data.api.*
import io.qkonnect.agent.data.local.TokenStore
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AgentRepository @Inject constructor(
    private val api: ApiService,
    private val tokenStore: TokenStore,
) {
    /** Login and persist JWT + profile. */
    suspend fun login(name: String, pin: String): AgentDto {
        val resp = api.login(LoginRequest(name, pin))
        tokenStore.token = resp.access_token
        tokenStore.agentName = resp.agent.name
        tokenStore.agentId = resp.agent.id
        tokenStore.isAdmin = resp.agent.is_admin
        return resp.agent
    }

    fun isLoggedIn(): Boolean = tokenStore.token != null

    fun isAdmin(): Boolean = tokenStore.isAdmin

    fun currentAgentName(): String? = tokenStore.agentName

    fun logout() = tokenStore.clear()

    suspend fun placeCall(customerNumber: String): PlaceCallResponse {
        return api.placeCall(PlaceCallRequest(customer_number = customerNumber))
    }

    suspend fun getCalls(allAgents: Boolean = false): List<CallDto> {
        return api.getCalls(allAgents = allAgents)
    }

    suspend fun listAgents(): List<AgentDto> = api.listAgents()

    suspend fun createAgent(
        name: String,
        pin: String,
        extension: String?,
        mobile: String?,
        did: String?,
        isAdmin: Boolean = false,
    ): AgentDto {
        return api.createAgent(
            AgentCreateRequest(
                name = name,
                pin = pin,
                extension = extension,
                mobile = mobile,
                did = did,
                is_admin = isAdmin,
            )
        )
    }

    suspend fun deleteAgent(id: Int) = api.deleteAgent(id)
}
