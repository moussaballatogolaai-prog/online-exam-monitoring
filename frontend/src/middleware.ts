import type { NextRequest } from "next/server";
import { NextResponse } from "next/server";

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Routes publiques (accessibles sans authentification)
  const publicPaths = ["/login"];
  const isPublicPath = publicPaths.some((path) => pathname.startsWith(path));

  // La page racine '/' gère sa propre logique de redirection
  if (pathname === "/") {
    return NextResponse.next();
  }

  // Si c'est une route publique, laisser passer
  if (isPublicPath) {
    return NextResponse.next();
  }

  // Pour toutes les autres routes, laisser passer
  // La vérification d'auth se fait côté client via le store
  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    "/((?!api|_next/static|_next/image|favicon.ico).*)",
  ],
};
