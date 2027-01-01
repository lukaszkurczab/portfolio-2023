module.exports = {
  // the folder is named after its contents; netlify.toml says the same for files served without Next
  async headers() {
    return [
      {
        source: "/room/:version/:file",
        headers: [
          { key: "Cache-Control", value: "public, max-age=31536000, immutable" },
        ],
      },
    ];
  },
  // addresses of the old site
  async redirects() {
    return [
      { source: "/techStack", destination: "/#projects", permanent: true },
      { source: "/experience", destination: "/#experience", permanent: true },
      { source: "/contact", destination: "/#contact", permanent: true },
    ];
  },
};
