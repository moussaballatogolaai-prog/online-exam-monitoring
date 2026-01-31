"use client";

import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import ImageUpload from "@/components/ui/ImageUpload";
import Modal from "@/components/ui/Modal";
import api, { apiMultipart } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import {
  ArrowLeft,
  Camera,
  CheckCircle,
  Edit,
  Search,
  Shield,
  Trash2,
  UserCheck,
  UserPlus,
  UserX,
  XCircle,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function AdminUsersPage() {
  const router = useRouter();

  const [users, setUsers] = useState<any[]>([]);
  const [unverifiedUsers, setUnverifiedUsers] = useState<any[]>([]); // ✅ NOUVEAU
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState("");
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [selectedUser, setSelectedUser] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<"all" | "unverified">("all"); // ✅ NOUVEAU

  const fetchUsers = useCallback(async () => {
    try {
      const { data } = await api.get("/api/admin/users");
      setUsers(data.users);
    } catch (error) {
      toast.error("Erreur lors du chargement des utilisateurs");
    } finally {
      setIsLoading(false);
    }
  }, []);

  // ✅ NOUVEAU : Récupération des utilisateurs non vérifiés
  const fetchUnverifiedUsers = useCallback(async () => {
    try {
      const { data } = await api.get("/api/admin/users/unverified");
      setUnverifiedUsers(data.users || []);
    } catch (error) {
      console.error("Erreur lors du chargement des utilisateurs non vérifiés");
    }
  }, []);

  useEffect(() => {
    fetchUsers();
    fetchUnverifiedUsers(); // ✅ NOUVEAU
  }, [fetchUsers, fetchUnverifiedUsers]);

  const handleDeleteUser = async (userId: number, userName: string) => {
    const confirm = window.confirm(
      `Êtes-vous sûr de vouloir supprimer ${userName} ?`,
    );
    if (!confirm) return;

    try {
      const { data } = await api.delete(`/api/admin/users/${userId}`);

      if (data.success) {
        toast.success("Utilisateur supprimé avec succès");
        fetchUsers();
        fetchUnverifiedUsers();
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la suppression",
      );
    }
  };

  // ✅ NOUVEAU : Vérifier un utilisateur
  const handleVerifyUser = async (userId: number, userName: string) => {
    try {
      const { data } = await api.post(`/api/admin/users/${userId}/verify`);

      if (data.success) {
        toast.success(`${userName} a été vérifié avec succès`);
        fetchUsers();
        fetchUnverifiedUsers();
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la vérification",
      );
    }
  };

  // ✅ NOUVEAU : Révoquer la vérification d'un utilisateur
  const handleUnverifyUser = async (userId: number, userName: string) => {
    const confirm = window.confirm(
      `Êtes-vous sûr de vouloir révoquer la vérification de ${userName} ?`,
    );
    if (!confirm) return;

    try {
      const { data } = await api.post(`/api/admin/users/${userId}/unverify`);

      if (data.success) {
        toast.success(`Vérification de ${userName} révoquée`);
        fetchUsers();
        fetchUnverifiedUsers();
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la révocation",
      );
    }
  };

  const handleEditUser = (user: any) => {
    setSelectedUser(user);
    setShowEditModal(true);
  };

  const displayedUsers = activeTab === "unverified" ? unverifiedUsers : users;
  const filteredUsers = displayedUsers.filter(
    (u) =>
      u.nom.toLowerCase().includes(searchTerm.toLowerCase()) ||
      u.matricule.toLowerCase().includes(searchTerm.toLowerCase()),
  );

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Chargement...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Button
            variant="ghost"
            onClick={() => router.push("/dashboard/admin")}
            className="mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Retour au dashboard
          </Button>

          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Gestion des utilisateurs
              </h1>
              <p className="text-gray-500 mt-1">
                {users.length} utilisateur{users.length > 1 ? "s" : ""} au total
                {unverifiedUsers.length > 0 && (
                  <span className="ml-2 text-orange-600 font-semibold">
                    • {unverifiedUsers.length} en attente de vérification
                  </span>
                )}
              </p>
            </div>

            <Button onClick={() => setShowCreateModal(true)}>
              <UserPlus className="w-4 h-4 mr-2" />
              Nouvel utilisateur
            </Button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* ✅ NOUVEAU : Onglets */}
        <div className="mb-6 flex gap-2">
          <Button
            variant={activeTab === "all" ? "primary" : "ghost"}
            onClick={() => setActiveTab("all")}
          >
            Tous les utilisateurs ({users.length})
          </Button>
          <Button
            variant={activeTab === "unverified" ? "primary" : "ghost"}
            onClick={() => setActiveTab("unverified")}
            className={unverifiedUsers.length > 0 ? "relative" : ""}
          >
            <Shield className="w-4 h-4 mr-2" />
            En attente de vérification ({unverifiedUsers.length})
            {unverifiedUsers.length > 0 && (
              <span className="absolute -top-1 -right-1 w-3 h-3 bg-orange-500 rounded-full animate-pulse"></span>
            )}
          </Button>
        </div>

        {/* Barre de recherche */}
        <Card className="mb-6">
          <CardContent className="py-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Rechercher par nom ou matricule..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          </CardContent>
        </Card>

        {/* Liste des utilisateurs */}
        <Card>
          <CardHeader>
            <CardTitle>
              {filteredUsers.length} utilisateur
              {filteredUsers.length > 1 ? "s" : ""}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Nom
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Matricule
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Rôle
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Visage
                    </th>
                    {/* ✅ NOUVEAU : Colonne vérification */}
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Vérification
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Créé le
                    </th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {filteredUsers.map((user) => (
                    <tr key={user.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium text-gray-900">
                          {user.nom}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm text-gray-500">
                          {user.matricule}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span
                          className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                            user.role === "ADMIN"
                              ? "bg-purple-100 text-purple-800"
                              : "bg-blue-100 text-blue-800"
                          }`}
                        >
                          {user.role}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {user.face_enrolled ? (
                          <div className="flex items-center gap-2">
                            <CheckCircle className="w-5 h-5 text-green-500" />
                            <span className="text-xs text-green-600">
                              Enregistré
                            </span>
                          </div>
                        ) : (
                          <div className="flex items-center gap-2">
                            <XCircle className="w-5 h-5 text-gray-300" />
                            <span className="text-xs text-gray-400">
                              Non enregistré
                            </span>
                          </div>
                        )}
                      </td>
                      {/* ✅ NOUVEAU : Statut de vérification */}
                      <td className="px-6 py-4 whitespace-nowrap">
                        {user.is_verified ? (
                          <div className="flex items-center gap-2">
                            <UserCheck className="w-5 h-5 text-green-500" />
                            <span className="text-xs text-green-600">
                              Vérifié
                            </span>
                          </div>
                        ) : (
                          <div className="flex items-center gap-2">
                            <UserX className="w-5 h-5 text-orange-500" />
                            <span className="text-xs text-orange-600">
                              En attente
                            </span>
                          </div>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {formatDate(user.created_at)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <div className="flex items-center justify-end gap-2">
                          {/* ✅ NOUVEAU : Boutons verify/unverify */}
                          {!user.is_verified ? (
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() =>
                                handleVerifyUser(user.id, user.nom)
                              }
                              className="text-green-600 hover:bg-green-50"
                            >
                              <UserCheck className="w-4 h-4" />
                            </Button>
                          ) : (
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() =>
                                handleUnverifyUser(user.id, user.nom)
                              }
                              className="text-orange-600 hover:bg-orange-50"
                            >
                              <UserX className="w-4 h-4" />
                            </Button>
                          )}

                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => handleEditUser(user)}
                          >
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button
                            size="sm"
                            variant="danger"
                            onClick={() => handleDeleteUser(user.id, user.nom)}
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Modal création */}
      {showCreateModal && (
        <CreateUserModal
          onClose={() => setShowCreateModal(false)}
          onSuccess={() => {
            setShowCreateModal(false);
            fetchUsers();
            fetchUnverifiedUsers();
          }}
        />
      )}

      {/* Modal édition */}
      {showEditModal && selectedUser && (
        <EditUserModal
          user={selectedUser}
          onClose={() => {
            setShowEditModal(false);
            setSelectedUser(null);
          }}
          onSuccess={() => {
            setShowEditModal(false);
            setSelectedUser(null);
            fetchUsers();
            fetchUnverifiedUsers();
          }}
        />
      )}
    </div>
  );
}

// Modal création (inchangé)
function CreateUserModal({
  onClose,
  onSuccess,
}: {
  onClose: () => void;
  onSuccess: () => void;
}) {
  const [nom, setNom] = useState("");
  const [matricule, setMatricule] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<"STUDENT" | "ADMIN">("STUDENT");
  const [images, setImages] = useState<File[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (images.length > 0 && images.length < 5) {
      toast.error("Minimum 5 images requises pour l'enrollment facial");
      return;
    }

    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append("nom", nom);
      formData.append("matricule", matricule);
      formData.append("password", password);
      formData.append("role", role);

      images.forEach((image) => {
        formData.append("images", image);
      });

      const { data } = await apiMultipart.post("/api/admin/users", formData);

      if (data.success || data.id) {
        toast.success(
          images.length >= 5
            ? "Utilisateur créé avec enrollment facial"
            : "Utilisateur créé (sans enrollment facial)",
        );
        onSuccess();
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Erreur lors de la création");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Modal
      isOpen={true}
      onClose={onClose}
      title="Créer un utilisateur"
      size="lg"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Nom complet
          </label>
          <input
            type="text"
            value={nom}
            onChange={(e) => setNom(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
            minLength={2}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Matricule
          </label>
          <input
            type="text"
            value={matricule}
            onChange={(e) => setMatricule(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
            minLength={3}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Mot de passe
          </label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
            minLength={6}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Rôle
          </label>
          <select
            value={role}
            onChange={(e) => setRole(e.target.value as "STUDENT" | "ADMIN")}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="STUDENT">Étudiant</option>
            <option value="ADMIN">Administrateur</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Camera className="w-4 h-4 inline mr-2" />
            Images pour enrollment facial (optionnel)
          </label>
          <ImageUpload
            onImagesChange={setImages}
            minImages={5}
            maxImages={10}
          />
        </div>

        <div className="flex gap-2 pt-4">
          <Button type="submit" className="flex-1" isLoading={isLoading}>
            Créer
          </Button>
          <Button
            type="button"
            variant="ghost"
            onClick={onClose}
            disabled={isLoading}
          >
            Annuler
          </Button>
        </div>
      </form>
    </Modal>
  );
}

// Modal édition (inchangé)
function EditUserModal({
  user,
  onClose,
  onSuccess,
}: {
  user: any;
  onClose: () => void;
  onSuccess: () => void;
}) {
  const [nom, setNom] = useState(user.nom);
  const [matricule, setMatricule] = useState(user.matricule);
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<"STUDENT" | "ADMIN">(user.role);
  const [images, setImages] = useState<File[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (images.length > 0 && images.length < 5) {
      toast.error("Minimum 5 images requises pour l'enrollment facial");
      return;
    }

    setIsLoading(true);

    try {
      const formData = new FormData();
      if (nom !== user.nom) formData.append("nom", nom);
      if (matricule !== user.matricule) formData.append("matricule", matricule);
      if (password) formData.append("password", password);
      if (role !== user.role) formData.append("role", role);

      images.forEach((image) => {
        formData.append("images", image);
      });

      const { data } = await apiMultipart.put(
        `/api/admin/users/${user.id}`,
        formData,
      );

      if (data.success) {
        toast.success("Utilisateur modifié avec succès");
        onSuccess();
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la modification",
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Modal
      isOpen={true}
      onClose={onClose}
      title="Modifier l'utilisateur"
      size="lg"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Nom complet
          </label>
          <input
            type="text"
            value={nom}
            onChange={(e) => setNom(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
            minLength={2}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Matricule
          </label>
          <input
            type="text"
            value={matricule}
            onChange={(e) => setMatricule(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            required
            minLength={3}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Nouveau mot de passe (laisser vide pour ne pas changer)
          </label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            minLength={6}
            placeholder="••••••••"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Rôle
          </label>
          <select
            value={role}
            onChange={(e) => setRole(e.target.value as "STUDENT" | "ADMIN")}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="STUDENT">Étudiant</option>
            <option value="ADMIN">Administrateur</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            <Camera className="w-4 h-4 inline mr-2" />
            Nouvelles images pour re-enrollment (optionnel)
          </label>
          <ImageUpload
            onImagesChange={setImages}
            minImages={5}
            maxImages={10}
            existingImages={user.face_enrolled ? 5 : 0}
          />
        </div>

        <div className="flex gap-2 pt-4">
          <Button type="submit" className="flex-1" isLoading={isLoading}>
            Modifier
          </Button>
          <Button
            type="button"
            variant="ghost"
            onClick={onClose}
            disabled={isLoading}
          >
            Annuler
          </Button>
        </div>
      </form>
    </Modal>
  );
}
