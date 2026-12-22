// Ruta 13: entrar directo con Google y con Apple en el iPhone. Lo llama Scripts/Nube/EntradaDirecta.cs.
//  - Google: SDK GoogleSignIn (pod, ver Editor/EntradaDirectaDependencies.xml). El token sale para el cliente web.
//  - Apple: AuthenticationServices (capacidad "Sign in with Apple", Editor/EntradaIos.cs).
// Contesta con UnitySendMessage("R13Entrada", "Llego", "estado|token|correo|error").
// Unity compila sin excepciones de Objective-C: no se puede usar @try.

#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import <AuthenticationServices/AuthenticationServices.h>
#import <GoogleSignIn/GoogleSignIn.h>
#include "UnityInterface.h"
#include "PluginBase/AppDelegateListener.h"

static NSString* R13Limpio(NSString* s) { return [(s ?: @"") stringByReplacingOccurrencesOfString:@"|" withString:@"/"]; }

static void R13Contesta(NSString* estado, NSString* token, NSString* correo, NSString* error)
{
    NSString* t = [NSString stringWithFormat:@"%@|%@|%@|%@", estado, R13Limpio(token), R13Limpio(correo), R13Limpio(error)];
    UnitySendMessage("R13Entrada", "Llego", t.UTF8String);
}

static UIViewController* R13Delante(void)
{
    UIViewController* vc = UnityGetGLViewController();
    while (vc.presentedViewController != nil && !vc.presentedViewController.isBeingDismissed) vc = vc.presentedViewController;
    return vc;
}

// ---- Google ----

@interface R13Enlaces : NSObject<AppDelegateListener>
@end

@implementation R13Enlaces
+ (void)load
{
    static R13Enlaces* uno;
    uno = [R13Enlaces new];
    UnityRegisterAppDelegateListener(uno);
}
- (void)onOpenURL:(NSNotification*)n
{
    NSURL* url = n.userInfo[@"url"];
    if ([url isKindOfClass:[NSURL class]]) [GIDSignIn.sharedInstance handleURL:url];
}
@end

// GoogleSignIn lanza una excepcion si falta su esquema de enlace, y cerraria el juego: se comprueba antes.
static BOOL R13TieneEsquema(NSString* esquema)
{
    for (NSDictionary* t in [NSBundle.mainBundle objectForInfoDictionaryKey:@"CFBundleURLTypes"])
        for (NSString* s in t[@"CFBundleURLSchemes"])
            if ([s isKindOfClass:[NSString class]] && [s caseInsensitiveCompare:esquema] == NSOrderedSame) return YES;
    return NO;
}

extern "C" void _R13GoogleEntrar(const char* iphone, const char* web)
{
    NSString* cliente = [NSString stringWithUTF8String:iphone ?: ""];
    NSString* servidor = [NSString stringWithUTF8String:web ?: ""];
    dispatch_async(dispatch_get_main_queue(), ^{
        NSArray* partes = [cliente componentsSeparatedByString:@"."];
        NSString* esquema = [[[partes reverseObjectEnumerator] allObjects] componentsJoinedByString:@"."];
        if (cliente.length == 0 || !R13TieneEsquema(esquema)) { R13Contesta(@"error", nil, nil, @"falta el esquema de Google"); return; }
        GIDSignIn* g = GIDSignIn.sharedInstance;
        g.configuration = [[GIDConfiguration alloc] initWithClientID:cliente serverClientID:servidor];
        [g signInWithPresentingViewController:R13Delante() completion:^(GIDSignInResult* r, NSError* e) {
            if (e != nil)
            {
                BOOL cerro = [e.domain isEqualToString:kGIDSignInErrorDomain] && e.code == kGIDSignInErrorCodeCanceled;
                R13Contesta(cerro ? @"cancelada" : @"error", nil, nil, cerro ? nil : e.localizedDescription);
                return;
            }
            NSString* token = r.user.idToken.tokenString;
            if (token.length == 0) { R13Contesta(@"error", nil, nil, @"sin idToken"); return; }
            R13Contesta(@"bien", token, r.user.profile.email, nil);
        }];
    });
}

extern "C" void _R13GoogleSalir(void) { dispatch_async(dispatch_get_main_queue(), ^{ [GIDSignIn.sharedInstance signOut]; }); }

// ---- Apple ----

@interface R13Apple : NSObject<ASAuthorizationControllerDelegate, ASAuthorizationControllerPresentationContextProviding>
@end

static R13Apple* r13Apple;
static ASAuthorizationController* r13Control;

@implementation R13Apple
- (ASPresentationAnchor)presentationAnchorForAuthorizationController:(ASAuthorizationController*)c
{
    UIWindow* w = R13Delante().view.window;
    return w != nil ? w : UnityGetGLViewController().view.window;
}
- (void)authorizationController:(ASAuthorizationController*)c didCompleteWithAuthorization:(ASAuthorization*)a
{
    id cred = a.credential;
    if (![cred isKindOfClass:[ASAuthorizationAppleIDCredential class]]) { R13Contesta(@"error", nil, nil, @"credencial inesperada"); [self acaba]; return; }
    ASAuthorizationAppleIDCredential* apple = (ASAuthorizationAppleIDCredential*)cred;
    NSString* token = apple.identityToken != nil ? [[NSString alloc] initWithData:apple.identityToken encoding:NSUTF8StringEncoding] : nil;
    if (token.length == 0) R13Contesta(@"error", nil, nil, @"sin identityToken");
    else R13Contesta(@"bien", token, apple.email, nil);
    [self acaba];
}
- (void)authorizationController:(ASAuthorizationController*)c didCompleteWithError:(NSError*)e
{
    BOOL cerro = [e.domain isEqualToString:ASAuthorizationErrorDomain] && e.code == ASAuthorizationErrorCanceled;
    R13Contesta(cerro ? @"cancelada" : @"error", nil, nil, cerro ? nil : e.localizedDescription);
    [self acaba];
}
- (void)acaba { r13Control = nil; r13Apple = nil; }
@end

extern "C" void _R13AppleEntrar(void)
{
    dispatch_async(dispatch_get_main_queue(), ^{
        ASAuthorizationAppleIDRequest* p = [[ASAuthorizationAppleIDProvider new] createRequest];
        p.requestedScopes = @[ ASAuthorizationScopeEmail ];
        r13Apple = [R13Apple new];
        r13Control = [[ASAuthorizationController alloc] initWithAuthorizationRequests:@[ p ]];
        r13Control.delegate = r13Apple;
        r13Control.presentationContextProvider = r13Apple;
        [r13Control performRequests];
    });
}
