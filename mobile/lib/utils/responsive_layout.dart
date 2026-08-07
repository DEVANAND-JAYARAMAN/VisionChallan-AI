import 'package:flutter/material.dart';

class ResponsiveLayout {
  static double getScreenWidth(BuildContext context) {
    return MediaQuery.of(context).size.width;
  }

  static double getScreenHeight(BuildContext context) {
    return MediaQuery.of(context).size.height;
  }

  static bool isMobile(BuildContext context) {
    final width = getScreenWidth(context);
    return width < 600;
  }

  static bool isTablet(BuildContext context) {
    final width = getScreenWidth(context);
    return width >= 600 && width < 1200;
  }

  static bool isDesktop(BuildContext context) {
    final width = getScreenWidth(context);
    return width >= 1200;
  }

  static double calculateResponsiveFontSize(BuildContext context, double baseSize) {
    final screenWidth = getScreenWidth(context);
    if (screenWidth < 360) {
      return baseSize * 0.8;
    } else if (screenWidth < 480) {
      return baseSize * 0.9;
    } else if (screenWidth < 768) {
      return baseSize;
    } else {
      return baseSize * 1.1;
    }
  }

  static double calculateResponsivePadding(BuildContext context, double basePadding) {
    final screenWidth = getScreenWidth(context);
    if (screenWidth < 360) {
      return basePadding * 0.7;
    } else if (screenWidth < 480) {
      return basePadding * 0.8;
    } else if (screenWidth < 768) {
      return basePadding;
    } else {
      return basePadding * 1.2;
    }
  }

  static double calculateResponsiveButtonHeight(BuildContext context) {
    final screenHeight = getScreenHeight(context);
    if (screenHeight < 600) {
      return 45;
    } else if (screenHeight < 800) {
      return 50;
    } else {
      return 55;
    }
  }
}