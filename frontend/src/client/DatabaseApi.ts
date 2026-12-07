import type { Color } from "@/model/Color";
import type { Part } from "@/model/Part";
import type { SetInfo } from "@/model/SetInfo";
import type { SetOverview } from "@/model/SetOverview";
import axios from "axios";
import { onMounted, ref } from "vue";

export const useColors = () => {
  const colors = ref<Record<number, Color>>({});

  const fetchColors = async (): Promise<void> => {
    colors.value = (await axios.get("/lego_liste/database/colors.json"))?.data;
  };

  onMounted(fetchColors);

  return {
    colors,
    fetchColors,
  };
};

export const useParts = () => {
  const fetchPart = async (partId: string): Promise<Part> => {
    const partResponse = await axios.get(`/lego_liste/database/parts/${partId}.json`);

    if (partResponse.headers["content-type"]?.includes("application/json")) {
      return {
        ...partResponse.data,
        id: partId,
      } as Part;
    }

    throw new Error("Response is not JSON");
  };

  return {
    fetchPart,
  };
};

export const useSetInfos = () => {
  const fetchSetInfo = async (setId: number): Promise<SetInfo> => {
    const setInfoResponse = await axios.get(`/lego_liste/database/info/${setId}.json`);

    if (setInfoResponse.headers["content-type"]?.includes("application/json")) {
      return {
        ...setInfoResponse.data,
        id: setId,
      } as SetInfo;
    }

    throw new Error(`set info not found: ${setId}`);
  };

  return {
    fetchSetInfo,
  };
};

export const useSets = () => {
  const fetchSets = async (): Promise<SetOverview[]> => {
    const setsResponse = await axios.get("/lego_liste/database/sets.json");

    if (setsResponse.headers["content-type"]?.includes("application/json")) {
      return setsResponse.data as SetOverview[];
    }

    throw new Error("sets overview not found");
  };

  return {
    fetchSets,
  };
};
