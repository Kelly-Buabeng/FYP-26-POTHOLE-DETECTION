import Image from "next/image";
import p0 from "./roads/about.webp";
import p1 from "./roads/how-it-works.webp";
import p2 from "./roads/partnerships.webp";
import p3 from "./roads/impact.webp";
import p4 from "./roads/help.webp";
import p5 from "./roads/contact.webp";
const images = {
  about: {
    src: p0,
    alt: "Aerial view of central Accra and its intersecting roads",
    credit: "Amanor kwaku",
    file: "A_drone_footage_of_Accra_central,_Ghana.jpg",
    share: true,
  },
  "how-it-works": {
    src: p1,
    alt: "Road workers repairing a lane behind safety barriers",
    credit: "SAgbley",
    file: "Workers_reparing_the_road.jpg",
    share: true,
  },
  partnerships: {
    src: p2,
    alt: "Two construction workers mixing concrete together in Ghana",
    credit: "Gkbediako",
    file: "Ghanaian_Construction_Workers.jpg",
    share: true,
  },
  impact: {
    src: p3,
    alt: "Lanes running beneath the Tetteh Quarshie Interchange in Accra",
    credit: "Masssly",
    file: "Tetteh_Quarshie_Interchange_4.jpg",
    share: true,
  },
  help: {
    src: p4,
    alt: "Pedestrians walking towards the lighthouse in Accra",
    credit: "Bukulu Steven",
    file: "Walk_way_to_the_Light_Tower_in_Accra,_Ghana.jpg",
    share: true,
  },
  contact: {
    src: p5,
    alt: "Vehicles on an Accra highway beneath a bright sky",
    credit: "jbdodane",
    file: "Accra_Highway.jpg",
    share: false,
  },
};
export function RoadPhoto({ name }: { name: string }) {
  const photo = images[name as keyof typeof images];
  if (!photo) return null;
  return (
    <figure className="story-photo">
      <Image src={photo.src} alt={photo.alt} sizes="(max-width: 800px) 92vw, 37vw" />
      <figcaption>
        <a href={"https://commons.wikimedia.org/wiki/File:" + photo.file}>{photo.credit}</a> ·{" "}
        <a
          href={"https://creativecommons.org/licenses/" + (photo.share ? "by-sa/4.0/" : "by/2.0/")}
        >
          {photo.share ? "CC BY-SA 4.0" : "CC BY 2.0"}
        </a>{" "}
        · cropped
      </figcaption>
    </figure>
  );
}
