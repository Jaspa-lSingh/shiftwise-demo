import DemoButtons from "./DemoButtons";

const DemoLogin = () => (
  <div className="min-h-[70vh] flex items-center justify-center px-4 bg-gradient-to-br from-gray-50 to-blue-50">
    <div className="bg-white rounded-2xl shadow-xl p-8 max-w-lg w-full">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Try the Shiftwise demo</h1>
      <p className="text-gray-600 mb-6">
        The full app signs people in with an emailed code, a password and an ID code. Here you can skip that and look
        around.
      </p>
      <DemoButtons />
    </div>
  </div>
);

export default DemoLogin;
