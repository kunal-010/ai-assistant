export const formatDateISO = (date: Date): string =>
  date.toISOString().split("T")[0];

export const getTodayISO = (): string => formatDateISO(new Date());

export const getYesterdayISO = (): string => {
  const today = new Date();
  const yesterday = new Date(today);
  yesterday.setDate(today.getDate() - 1);
  return formatDateISO(yesterday);
};

export const formatFullDate = (date: Date): string =>
  date.toLocaleDateString("en-US", {
    weekday: "long",
    month: "long",
    day: "numeric",
  });
