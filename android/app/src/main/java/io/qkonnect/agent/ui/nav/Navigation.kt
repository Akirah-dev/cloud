package io.qkonnect.agent.ui.nav

import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.People
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.*
import io.qkonnect.agent.ui.admin.AdminScreen
import io.qkonnect.agent.ui.dialpad.DialpadScreen
import io.qkonnect.agent.ui.history.CallHistoryScreen
import io.qkonnect.agent.ui.login.LoginScreen
import io.qkonnect.agent.ui.login.LoginViewModel

sealed class Screen(val route: String, val label: String, val icon: ImageVector) {
    data object Dialpad : Screen("dialpad", "Dialpad", Icons.Default.Call)
    data object History : Screen("history", "History", Icons.Default.History)
    data object Admin : Screen("admin", "Agents", Icons.Default.People)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AppNavGraph() {
    val loginVm: LoginViewModel = hiltViewModel()
    val loggedIn by loginVm.loggedIn.collectAsState()
    val isAdmin by loginVm.isAdmin.collectAsState()

    if (!loggedIn) {
        LoginScreen(viewModel = loginVm)
        return
    }

    val navController = rememberNavController()
    val bottomItems = buildList {
        add(Screen.Dialpad)
        add(Screen.History)
        if (isAdmin) add(Screen.Admin)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Qkonnect Agent") },
                actions = {
                    TextButton(onClick = { loginVm.logout() }) {
                        Text("Logout")
                    }
                }
            )
        },
        bottomBar = {
            NavigationBar {
                val navBackStack by navController.currentBackStackEntryAsState()
                val currentRoute = navBackStack?.destination?.route
                bottomItems.forEach { screen ->
                    NavigationBarItem(
                        icon = { Icon(screen.icon, contentDescription = screen.label) },
                        label = { Text(screen.label) },
                        selected = currentRoute == screen.route,
                        onClick = {
                            navController.navigate(screen.route) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        }
                    )
                }
            }
        }
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Screen.Dialpad.route,
            modifier = Modifier.padding(padding),
        ) {
            composable(Screen.Dialpad.route) { DialpadScreen() }
            composable(Screen.History.route) { CallHistoryScreen() }
            composable(Screen.Admin.route) { AdminScreen() }
        }
    }
}
