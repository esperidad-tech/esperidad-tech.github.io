import SwiftUI
import Capacitor

// Brumeval (jeu/appli) — le modèle de Capacitor 9, avec trois choses en plus pour un jeu :
// la barre d'état cachée, la barre du bas discrète, et l'écran qui ne s'éteint jamais pendant qu'on joue.
@main
struct CapacitorApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) var appDelegate
    @Environment(\.scenePhase) private var phase

    var body: some Scene {
        WindowGroup {
            CapacitorView()
                .ignoresSafeArea()
                .statusBarHidden(true)
                .persistentSystemOverlays(.hidden)
                .onOpenURL { url in
                    SceneDelegateProxy.shared.handle(openURL: url)
                }
                .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { activity in
                    SceneDelegateProxy.shared.handle(userActivity: activity)
                }
        }
        .onChange(of: phase) { nouvelle in
            // (l'écran reste allumé tant que le jeu est devant : iOS remet sa veille à chaque retour, on la recoupe)
            if nouvelle == .active { UIApplication.shared.isIdleTimerDisabled = true }
        }
    }
}
