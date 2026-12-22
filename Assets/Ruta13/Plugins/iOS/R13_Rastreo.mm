// Ruta 13: la pregunta de Apple sobre los anuncios a medida (App Tracking Transparency). La llama Scripts/Nube/AnunciosLevelPlay.cs;
// el texto lo pone Editor/AnunciosIos.cs en Info.plist (sin el, iOS cierra el juego).
#import <AppTrackingTransparency/AppTrackingTransparency.h>
#import <UIKit/UIKit.h>

typedef void (*R13Rastreo)(int estado);

extern "C"
{
    // 0 sin preguntar, 1 restringido, 2 no, 3 si
    int _R13RastreoEstado() { return (int)[ATTrackingManager trackingAuthorizationStatus]; }

    // La app esta delante del todo: si no, iOS contesta 0 sin enseñar la pregunta («returning 0 due to backgrounded app»).
    int _R13RastreoDelante() { return [UIApplication sharedApplication].applicationState == UIApplicationStateActive ? 1 : 0; }

    void _R13RastreoPedir(R13Rastreo listo)
    {
        [ATTrackingManager requestTrackingAuthorizationWithCompletionHandler:^(ATTrackingManagerAuthorizationStatus e) {
            dispatch_async(dispatch_get_main_queue(), ^{ if (listo) listo((int)e); });
        }];
    }
}
