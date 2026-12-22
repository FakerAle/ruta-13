#import <UIKit/UIKit.h>

// Toques hapticos suaves: 0 ligero, 1 medio, 2 llegada.
extern "C" void R13_Vibra(int fuerza)
{
    dispatch_async(dispatch_get_main_queue(), ^{
        if (fuerza >= 2) { UINotificationFeedbackGenerator *n = [UINotificationFeedbackGenerator new]; [n notificationOccurred:UINotificationFeedbackTypeSuccess]; return; }
        UIImpactFeedbackGenerator *g = [[UIImpactFeedbackGenerator alloc] initWithStyle:fuerza == 0 ? UIImpactFeedbackStyleLight : UIImpactFeedbackStyleMedium];
        [g impactOccurred];
    });
}
