import type { LocationRead, OrganizationRead } from "@scheduler/shared";
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { api } from "./api";
import { useAuth } from "./auth";

type WorkspaceContextValue = {
  isLoading: boolean;
  organizations: OrganizationRead[];
  locations: LocationRead[];
  selectedOrgId: string | null;
  selectedLocationId: string | null;
  setSelectedOrgId: (orgId: string) => Promise<void>;
  setSelectedLocationId: (locationId: string) => void;
  refreshWorkspace: () => Promise<void>;
};

const SELECTED_ORG_KEY = "scheduler:selected-org-id";
const SELECTED_LOCATION_KEY = "scheduler:selected-location-id";

const WorkspaceContext = createContext<WorkspaceContextValue | undefined>(undefined);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const { session } = useAuth();
  const [isLoading, setIsLoading] = useState(true);
  const [organizations, setOrganizations] = useState<OrganizationRead[]>([]);
  const [locations, setLocations] = useState<LocationRead[]>([]);
  const [selectedOrgId, setSelectedOrgIdState] = useState<string | null>(
    () => window.localStorage.getItem(SELECTED_ORG_KEY),
  );
  const [selectedLocationId, setSelectedLocationIdState] = useState<string | null>(
    () => window.localStorage.getItem(SELECTED_LOCATION_KEY),
  );

  async function refreshWorkspace() {
    if (!session) {
      setOrganizations([]);
      setLocations([]);
      setSelectedOrgIdState(null);
      setSelectedLocationIdState(null);
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    const nextOrganizations = await api.listOrgs();
    setOrganizations(nextOrganizations);

    const nextOrgId =
      nextOrganizations.find((org) => org.id === selectedOrgId)?.id ??
      nextOrganizations[0]?.id ??
      null;
    setSelectedOrgIdState(nextOrgId);

    if (!nextOrgId) {
      setLocations([]);
      setSelectedLocationIdState(null);
      setIsLoading(false);
      return;
    }

    const nextLocations = await api.listLocations(nextOrgId);
    setLocations(nextLocations);
    const nextLocationId =
      nextLocations.find((location) => location.id === selectedLocationId)?.id ??
      nextLocations[0]?.id ??
      null;
    setSelectedLocationIdState(nextLocationId);
    setIsLoading(false);
  }

  useEffect(() => {
    void refreshWorkspace();
  }, [session]);

  useEffect(() => {
    if (selectedOrgId) {
      window.localStorage.setItem(SELECTED_ORG_KEY, selectedOrgId);
    } else {
      window.localStorage.removeItem(SELECTED_ORG_KEY);
    }
  }, [selectedOrgId]);

  useEffect(() => {
    if (selectedLocationId) {
      window.localStorage.setItem(SELECTED_LOCATION_KEY, selectedLocationId);
    } else {
      window.localStorage.removeItem(SELECTED_LOCATION_KEY);
    }
  }, [selectedLocationId]);

  async function setSelectedOrgId(orgId: string) {
    setSelectedOrgIdState(orgId);
    setIsLoading(true);
    const nextLocations = await api.listLocations(orgId);
    setLocations(nextLocations);
    setSelectedLocationIdState(nextLocations[0]?.id ?? null);
    setIsLoading(false);
  }

  return (
    <WorkspaceContext.Provider
      value={{
        isLoading,
        organizations,
        locations,
        selectedOrgId,
        selectedLocationId,
        setSelectedOrgId,
        setSelectedLocationId: setSelectedLocationIdState,
        refreshWorkspace,
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used inside WorkspaceProvider");
  }
  return context;
}

